import hashlib
import hmac
import os
from datetime import date, datetime, timezone
from html import escape

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse, Response
from io import BytesIO
from PIL import Image

from app.core.config import SUPABASE_URL, SUPABASE_KEY, CRON_SECRET_KEY, TMDB_API_KEY

digest_app = APIRouter()

SITE_URL = 'https://movie-sphere-sigma.vercel.app'
API_URL = 'https://movie-sphere-backend.vercel.app'
REST = f'{SUPABASE_URL}/rest/v1'
BATCH_SIZE = 20   # emails per cron run (keeps us under Vercel's time limit)
SUBJECT = '🎬 MovieSphere this week: new releases & trending'

# Brevo settings: BREVO_API_KEY is the API key, EMAIL_USER is the verified sender address
BREVO_API_KEY = os.getenv('BREVO_API_KEY')
EMAIL_USER = os.getenv('EMAIL_USER')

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

def _card(x):
    url = f"{SITE_URL}/{x['type']}/{x['id']}?utm_source=email&utm_medium=digest"
    kind = 'TV Show' if x['type'] == 'tv' else 'Movie'
    badge = ''
    if x['rating']:
        badge = (f'<span style="display:inline-block;background:#0b0d17;color:#fbbf24;font-size:11px;'
                 f'font-weight:700;padding:3px 9px;border-radius:999px;">&#9733; {x["rating"]:.1f}</span>')
    return (
        f'<td width="33%" valign="top" style="padding:8px;">'
        f'<a href="{url}" style="text-decoration:none;display:block;">'
        f'<div style="border-radius:14px;overflow:hidden;background:#1a1d3a;">'
        f'<img src="{x["poster"]}" width="100%" alt="{escape(x["title"])}" '
        f'style="display:block;width:100%;height:auto;border:0;" /></div>'
        f'<div style="padding:10px 2px 0;">'
        f'<div style="font-size:13px;font-weight:700;color:#f1f5f9;line-height:1.3;">{escape(x["title"])}</div>'
        f'<div style="margin-top:6px;">{badge} <span style="font-size:11px;color:#a5b4fc;font-weight:600;">{kind}</span></div>'
        f'</div></a></td>'
    )


def _grid(items):
    rows = []
    for start in range(0, len(items), 3):
        cells = [_card(x) for x in items[start:start + 3]]
        while len(cells) < 3:
            cells.append('<td width="33%"></td>')
        rows.append(f'<tr>{"".join(cells)}</tr>')
    return (f'<table class="msp-grid" width="100%" cellpadding="0" cellspacing="0" role="presentation">'
            f'{"".join(rows)}</table>')


def _section(title, eyebrow, items, accent):
    if not items:
        return ''
    return (
        f'<tr><td style="padding:26px 28px 4px;">'
        f'<div style="font-size:11px;letter-spacing:2px;text-transform:uppercase;font-weight:800;color:{accent};">{eyebrow}</div>'
        f'<div style="font-size:22px;font-weight:800;color:#f8fafc;margin-top:6px;">{title}</div>'
        f'</td></tr>'
        f'<tr><td style="padding:6px 20px 14px;">{_grid(items)}</td></tr>'
    )


def _email_html(new, trending, unsubscribe_url):
    hero = (f'<img src="{API_URL}/MovieSphere/digest/hero.gif" width="600" alt="Trending posters" '
            f'style="display:block;width:100%;max-width:600px;height:auto;border:0;" />')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
@keyframes msp-glow {{ 0%,100% {{ box-shadow:0 0 0 0 rgba(99,102,241,.6); }} 60% {{ box-shadow:0 0 0 14px rgba(99,102,241,0); }} }}
.msp-cta {{ animation: msp-glow 2.4s ease-out infinite; }}
@media only screen and (max-width:620px) {{
  .msp-wrap {{ width:100% !important; border-radius:0 !important; }}
  .msp-grid td {{ display:block !important; width:100% !important; }}
}}
</style></head>
<body style="margin:0;padding:0;background:#070812;font-family:'Segoe UI',Arial,Helvetica,sans-serif;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">New in theaters and what everyone is watching this week</div>
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" bgcolor="#070812" style="background:#070812;padding:28px 0;">
<tr><td align="center">
<table class="msp-wrap" width="600" cellpadding="0" cellspacing="0" role="presentation" bgcolor="#0f1124" style="width:600px;max-width:600px;background:#0f1124;border-radius:22px;overflow:hidden;border:1px solid #1e2040;">
  <tr><td bgcolor="#6366f1" style="background:#6366f1;background-image:linear-gradient(135deg,#6366f1 0%,#a855f7 55%,#ec4899 100%);padding:30px 28px;">
    <div style="font-size:11px;letter-spacing:3px;text-transform:uppercase;color:#e0e7ff;font-weight:700;">Weekly picks</div>
    <div style="font-size:34px;font-weight:900;color:#ffffff;margin-top:8px;letter-spacing:-0.5px;">MovieSphere</div>
    <div style="font-size:14px;color:#eef2ff;margin-top:8px;line-height:1.5;">New in theaters, and what the world is watching right now.</div>
  </td></tr>
  <tr><td style="padding:0;background:#0f1124;">{hero}</td></tr>
  {_section('New in theaters', 'Just released', new, '#22d3ee')}
  {_section('Trending this week', 'Most watched', trending, '#f472b6')}
  <tr><td align="center" style="padding:18px 28px 8px;">
    <a class="msp-cta" href="{SITE_URL}?utm_source=email&utm_medium=digest" bgcolor="#6366f1"
       style="display:inline-block;padding:15px 36px;border-radius:14px;background:#6366f1;color:#ffffff;text-decoration:none;font-weight:800;font-size:15px;">
       Start watching &rarr;
    </a>
  </td></tr>
  <tr><td align="center" style="padding:24px 28px 28px;font-size:11px;color:#6b7280;line-height:1.7;border-top:1px solid #1e2040;">
    You're receiving this because you have a MovieSphere account.<br/>
    <a href="{unsubscribe_url}" style="color:#818cf8;">Unsubscribe</a> &middot; <a href="{SITE_URL}" style="color:#818cf8;">Visit MovieSphere</a>
  </td></tr>
</table></td></tr></table>
</body></html>'''


# ---------- sending through Brevo (HTTPS API) ----------

def _brevo_send(to, html):
    try:
        r = httpx.post(
            'https://api.brevo.com/v3/smtp/email',
            headers={'api-key': BREVO_API_KEY, 'accept': 'application/json', 'content-type': 'application/json'},
            json={
                'sender': {'name': 'MovieSphere', 'email': EMAIL_USER},
                'to': [{'email': to}],
                'subject': SUBJECT,
                'htmlContent': html,
                'textContent': f"Open MovieSphere to see this week's picks: {SITE_URL}",
            },
            timeout=15,
        )
        return r.status_code in (200, 201), r.text[:200]
    except Exception as e:
        return False, str(e)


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
    # One send per day: Saturday and Sunday each get their own digest.
    return date.today().isoformat()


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
    if not (BREVO_API_KEY and EMAIL_USER):
        raise HTTPException(status_code=500, detail='Email is not configured (BREVO_API_KEY / EMAIL_USER)')

    new, trending = _build_content()

    if test_email:
        ok, detail = _brevo_send(test_email, _email_html(new, trending, _unsub_url('test')))
        if not ok:
            raise HTTPException(status_code=502, detail=f'Brevo error: {detail}')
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
        ok, detail = _brevo_send(u['email'], _email_html(new, trending, _unsub_url(u['id'])))
        if ok:
            sent += 1
        else:
            failed += 1
            print(f'[Digest] Failed for {u["id"]}: {detail}', flush=True)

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


# ---------- animated hero strip (GIF) ----------

def _load_poster(url):
    try:
        r = httpx.get(url, timeout=8)
        if r.status_code != 200:
            return None
        return Image.open(BytesIO(r.content)).convert('RGB').resize((160, 240))
    except Exception:
        return None


@digest_app.get('/MovieSphere/digest/hero.gif')
def hero_gif():
    """Animated GIF of trending posters sliding in a loop. Works in Gmail and Outlook."""
    new, trending = _build_content()
    pool = (trending or new)[:5]
    posters = [img for img in (_load_poster(x['poster']) for x in pool) if img]
    if not posters:
        raise HTTPException(status_code=404, detail='No posters available')

    W, H, GAP = 600, 280, 18
    step = 160 + GAP
    cycle = step * len(posters)
    row = posters + posters          # repeat so the strip always fills the frame
    frames = []
    total = 30
    for f in range(total):
        frame = Image.new('RGB', (W, H), (15, 17, 36))
        offset = int(f * cycle / total)
        for i, p in enumerate(row):
            x = i * step - offset
            if -160 < x < W:
                frame.paste(p, (x, 20))
        frames.append(frame)

    buf = BytesIO()
    frames[0].save(buf, format='GIF', save_all=True, append_images=frames[1:], duration=90, loop=0)
    return Response(
        content=buf.getvalue(),
        media_type='image/gif',
        headers={'Cache-Control': 'public, max-age=3600, s-maxage=86400, stale-while-revalidate=604800'},
    )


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
