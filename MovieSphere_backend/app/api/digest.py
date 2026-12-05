import hashlib
import hmac
import os
import smtplib
from datetime import date, datetime, timezone
from email.message import EmailMessage
from html import escape

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse

from app.core.config import SUPABASE_URL, SUPABASE_KEY, CRON_SECRET_KEY, TMDB_API_KEY

digest_app = APIRouter()

SITE_URL = 'https://movie-sphere-sigma.vercel.app'
API_URL = 'https://movie-sphere-backend.vercel.app'
REST = f'{SUPABASE_URL}/rest/v1'
BATCH_SIZE = 20   # emails per cron run (keeps us under Vercel's time limit)
SUBJECT = '🎬 MovieSphere this week: new releases & trending'

# SMTP settings from Vercel environment variables
EMAIL_HOST = os.getenv('EMAIL_HOST') or 'smtp.gmail.com'
EMAIL_PORT = int(os.getenv('EMAIL_PORT') or 587)
EMAIL_USER = os.getenv('EMAIL_USER')
EMAIL_PASS = os.getenv('EMAIL_PASS')

HEADERS = {
    'apikey': SUPABASE_KEY,
    'Authorization': f'Bearer {SUPABASE_KEY}',
    'Content-Type': 'application/json',
    'Prefer': 'return=representation',
}


# ---------- content from TMDB ----------

def _tmdb(path, **params):
    r = httpx.get(
        f'https://api.themoviedb.org/3{path}',
        params={'api_key': TMDB_API_KEY, 'language': 'en-US', **params},
        timeout=10,
    )
    return (r.json().get('results') or []) if r.status_code == 200 else []


def _norm(item, kind=None):
    media = kind or item.get('media_type') or ('tv' if 'name' in item else 'movie')
    return {
        'id': item['id'],
        'type': media,
        'title': item.get('title') or item.get('name') or '',
        'poster': f"https://image.tmdb.org/t/p/w342{item['poster_path']}",
        'rating': item.get('vote_average') or 0,
    }


def _build_content():
    new = [_norm(i, 'movie') for i in _tmdb('/movie/now_playing', page=1) if i.get('poster_path')][:5]
    trending = [
        _norm(i) for i in _tmdb('/trending/all/week')
        if i.get('poster_path') and i.get('media_type') in ('movie', 'tv')
    ][:6]
    return new, trending


# ---------- email HTML ----------

def _grid(items):
    rows = []
    for start in range(0, len(items), 5):
        cells = []
        for x in items[start:start + 5]:
            url = f"{SITE_URL}/{x['type']}/{x['id']}"
            rating = f"&#11088; {x['rating']:.1f}/10" if x['rating'] else ''
            cells.append(
                f'<td width="20%" valign="top" style="padding:6px;">'
                f'<a href="{url}" style="text-decoration:none;color:#e2e8f0;">'
                f'<img src="{x["poster"]}" width="100%" alt="{escape(x["title"])}" '
                f'style="display:block;border-radius:10px;border:0;" />'
                f'<div style="font-size:12px;font-weight:600;margin-top:6px;">{escape(x["title"])}</div>'
                f'<div style="font-size:11px;color:#fbbf24;margin-top:2px;">{rating}</div>'
                f'</a></td>'
            )
        while len(cells) < 5:
            cells.append('<td width="20%"></td>')
        rows.append(f'<tr>{"".join(cells)}</tr>')
    return f'<table width="100%" cellpadding="0" cellspacing="0" role="presentation">{"".join(rows)}</table>'


def _section(title, subtitle, items):
    if not items:
        return ''
    return (
        f'<tr><td style="padding:24px 24px 8px;">'
        f'<div style="font-size:18px;font-weight:800;color:#f1f5f9;">{title}</div>'
        f'<div style="font-size:13px;color:#94a3b8;margin-top:4px;">{subtitle}</div>'
        f'</td></tr>'
        f'<tr><td style="padding:0 18px 12px;">{_grid(items)}</td></tr>'
    )


def _email_html(new, trending, unsubscribe_url):
    return f'''<!DOCTYPE html>
<html><body style="margin:0;padding:0;background:#0b0d17;font-family:Arial,Helvetica,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" style="background:#0b0d17;padding:24px 0;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" role="presentation" style="max-width:600px;width:100%;background:#12142a;border-radius:16px;overflow:hidden;">
  <tr><td style="background:linear-gradient(135deg,#6366f1,#a855f7);padding:28px 24px;">
    <div style="font-size:26px;font-weight:900;color:#ffffff;">MovieSphere</div>
    <div style="font-size:14px;color:#e0e7ff;margin-top:6px;">Your weekly picks: what's new and what everyone is watching</div>
  </td></tr>
  {_section('🎬 New in theaters', 'Fresh releases you can explore now', new)}
  {_section('🔥 Trending this week', 'Movies and shows getting the most attention', trending)}
  <tr><td align="center" style="padding:20px 24px 8px;">
    <a href="{SITE_URL}" style="display:inline-block;padding:12px 26px;border-radius:10px;background:#6366f1;color:#ffffff;text-decoration:none;font-weight:700;font-size:14px;">Open MovieSphere</a>
  </td></tr>
  <tr><td align="center" style="padding:20px 24px 26px;font-size:11px;color:#64748b;line-height:1.6;">
    You are receiving this because you have a MovieSphere account.<br/>
    <a href="{unsubscribe_url}" style="color:#818cf8;">Unsubscribe from weekly emails</a>
  </td></tr>
</table>
</td></tr></table>
</body></html>'''


# ---------- SMTP sending ----------

def _smtp_connect():
    server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT, timeout=20)
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(EMAIL_USER, EMAIL_PASS)
    return server


def _build_message(to, html):
    msg = EmailMessage()
    msg['To'] = to
    msg['From'] = f'MovieSphere <{EMAIL_USER}>'
    msg['Subject'] = SUBJECT
    msg.set_content(f"Open MovieSphere to see this week's picks: {SITE_URL}")
    msg.add_alternative(html, subtype='html')
    return msg


# ---------- users, opt-outs and state ----------

def _unsub_token(uid):
    return hmac.new(CRON_SECRET_KEY.encode(), uid.encode(), hashlib.sha256).hexdigest()[:32]


def _unsub_url(uid):
    return f'{API_URL}/MovieSphere/digest/unsubscribe?uid={uid}&token={_unsub_token(uid)}'


def _all_users(c):
    users, page = [], 1
    while True:
        r = c.get(
            f'{SUPABASE_URL}/auth/v1/admin/users',
            headers={'apikey': SUPABASE_KEY, 'Authorization': f'Bearer {SUPABASE_KEY}'},
            params={'page': page, 'per_page': 1000},
        )
        if r.status_code != 200:
            raise HTTPException(status_code=502, detail='Could not load users')
        batch = r.json().get('users', [])
        users.extend(batch)
        if len(batch) < 1000:
            break
        page += 1
    valid = [u for u in users if u.get('id') and u.get('email')]
    return sorted(valid, key=lambda u: u['id'])


def _opted_out(c):
    r = c.get(f'{REST}/digest_unsubscribes', headers=HEADERS, params={'select': 'user_id'})
    return {row['user_id'] for row in r.json()} if r.status_code == 200 else set()


def _week_key():
    y, w, _ = date.today().isocalendar()
    return f'{y}-W{w:02d}'


def _get_state(c, week):
    r = c.get(f'{REST}/digest_state', headers=HEADERS, params={'week': f'eq.{week}', 'select': '*'})
    rows = r.json() if r.status_code == 200 else []
    if rows:
        return rows[0]
    c.post(
        f'{REST}/digest_state',
        headers={**HEADERS, 'Prefer': 'resolution=merge-duplicates,return=representation'},
        params={'on_conflict': 'week'},
        json={'week': week, 'next_offset': 0, 'done': False},
    )
    return {'week': week, 'next_offset': 0, 'done': False}


def _save_state(c, week, offset, done):
    c.patch(
        f'{REST}/digest_state',
        headers=HEADERS,
        params={'week': f'eq.{week}'},
        json={'next_offset': offset, 'done': done, 'updated_at': datetime.now(timezone.utc).isoformat()},
    )


# ---------- endpoints ----------

@digest_app.api_route('/MovieSphere/digest/run', methods=['GET', 'POST'])
def run_digest(key: str = Query(...), test_email: str | None = Query(default=None)):
    """Called by cron. Sends one batch of the weekly digest. Use test_email to send one test copy."""
    if key != CRON_SECRET_KEY:
        raise HTTPException(status_code=403, detail='Invalid key')
    if not (EMAIL_USER and EMAIL_PASS):
        raise HTTPException(status_code=500, detail='Email is not configured (EMAIL_USER / EMAIL_PASS)')

    new, trending = _build_content()

    try:
        server = _smtp_connect()
    except smtplib.SMTPAuthenticationError:
        raise HTTPException(status_code=502, detail='SMTP login failed. Check EMAIL_PASS (use a Gmail App Password)')
    except Exception as e:
        raise HTTPException(status_code=502, detail=f'SMTP connection failed: {e}')

    try:
        if test_email:
            server.send_message(_build_message(test_email, _email_html(new, trending, _unsub_url('test'))))
            return {'test_sent': True, 'to': test_email}

        week = _week_key()
        with httpx.Client(timeout=20) as c:
            state = _get_state(c, week)
            if state['done']:
                return {'week': week, 'status': 'already_sent'}
            users = _all_users(c)
            skip = _opted_out(c)

        recipients = [u for u in users if u['id'] not in skip]
        offset = state['next_offset']
        batch = recipients[offset:offset + BATCH_SIZE]

        sent = failed = 0
        for u in batch:
            try:
                server.send_message(_build_message(u['email'], _email_html(new, trending, _unsub_url(u['id']))))
                sent += 1
            except Exception as e:
                failed += 1
                print(f'[Digest] Failed for {u["id"]}: {e}', flush=True)

        new_offset = offset + len(batch)
        done = new_offset >= len(recipients)
        with httpx.Client(timeout=20) as c:
            _save_state(c, week, new_offset, done)

        return {
            'week': week,
            'total_recipients': len(recipients),
            'sent': sent,
            'failed': failed,
            'next_offset': new_offset,
            'done': done,
        }
    finally:
        try:
            server.quit()
        except Exception:
            pass


@digest_app.get('/MovieSphere/digest/unsubscribe', response_class=HTMLResponse)
def unsubscribe(uid: str, token: str):
    if not hmac.compare_digest(token, _unsub_token(uid)):
        return HTMLResponse('<h3 style="font-family:Arial">This unsubscribe link is invalid.</h3>', status_code=400)
    with httpx.Client(timeout=15) as c:
        c.post(
            f'{REST}/digest_unsubscribes',
            headers={**HEADERS, 'Prefer': 'resolution=ignore-duplicates,return=minimal'},
            params={'on_conflict': 'user_id'},
            json={'user_id': uid},
        )
    return HTMLResponse(
        '<html><body style="background:#0b0d17;color:#e2e8f0;font-family:Arial;text-align:center;padding:60px 20px;">'
        '<h2>You are unsubscribed</h2><p>You will no longer receive MovieSphere weekly emails.</p>'
        f'<a href="{SITE_URL}" style="color:#818cf8;">Back to MovieSphere</a></body></html>'
    )
