import hashlib
import hmac
import os
import random
from datetime import date
from html import escape

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse

from app.core.config import CRON_SECRET_KEY, TMDB_API_KEY, GROQ_API_KEY
from app.api.digest import (
    BREVO_API_KEY, EMAIL_USER, SITE_URL, API_URL, REST, HEADERS,
    _all_users, _get_state, _save_state,
)

daily_app = APIRouter()

BATCH_SIZE = 10      # users per cron run (keeps us under Vercel's time limit)
MAX_ITEMS = 4        # watch list items per email
GROQ_MODELS = ['openai/gpt-oss-120b', 'llama-3.3-70b-versatile']
GROQ_TEMPERATURE = 1.4   # high creativity
STYLES = [
    'witty and playful', 'warm and cozy', 'dramatic, like a movie trailer voiceover',
    'mysterious and cinematic', 'nostalgic and reflective', 'hype and energetic',
    'dry British humour', 'poetic but short', 'friendly with a light pun',
    'late-night and atmospheric', 'bold and confident', 'curious, like a film critic friend',
]
LENGTHS = ['8 to 12', '12 to 18', '18 to 24']


# ---------- watch list data ----------

def _tmdb_detail(media_type, item_id):
    r = httpx.get(
        f'https://api.themoviedb.org/3/{media_type}/{item_id}',
        params={'api_key': TMDB_API_KEY, 'language': 'en-US'},
        timeout=8,
    )
    if r.status_code != 200:
        return None
    d = r.json()
    return {
        'id': item_id,
        'type': media_type,
        'title': d.get('title') or d.get('name') or '',
        'poster': f"https://image.tmdb.org/t/p/w342{d['poster_path']}" if d.get('poster_path') else '',
        'rating': d.get('vote_average') or 0,
        'year': (d.get('release_date') or d.get('first_air_date') or '')[:4],
    }


def _watch_list(c, user_id):
    r = c.get(
        f'{REST}/user_watch_later',
        headers=HEADERS,
        params={'user_id': f'eq.{user_id}', 'select': 'media_id,media_type',
                'order': 'added_at.desc', 'limit': str(MAX_ITEMS)},
    )
    rows = r.json() if r.status_code == 200 else []
    items = []
    for row in rows:
        d = _tmdb_detail(row['media_type'], row['media_id'])
        if d and d['title'] and d['poster']:
            items.append(d)
    return items


# ---------- AI opening line ----------

def _fallback_intro(name):
    hello = f'Hi {name},' if name else 'Hey there,'
    return f'{hello} something good is waiting for you in your list today.'


def _groq_key():
    return GROQ_API_KEY or os.getenv('groq_api_key') or os.getenv('GROQ_API_KEY')


def _generate_intro(name, titles):
    """Returns (text, source, error). A new, random style and length every call."""
    fallback = _fallback_intro(name)
    key = _groq_key()
    if not key:
        return fallback, 'fallback', 'Groq API key is missing on the server'

    style = random.choice(STYLES)
    length = random.choice(LENGTHS)
    pick = random.choice(titles)
    if name:
        who = 'Address the reader by the name "' + name + '".'
    else:
        who = 'Do not use any name, and do not start with "Hey there" or "Hi".'
    prompt = (
        'Write ONE original opening line for a movie and TV newsletter email. '
        'Style: ' + style + '. Length: ' + length + ' words. ' + who + ' '
        'Naturally mention the title "' + pick + '". '
        'Avoid clichés such as "tonight could be the night" and "your next favourite story". '
        'At most one emoji. Output only the line, with no quotes and no explanation.'
    )

    last_err = ''
    for model in GROQ_MODELS:
        try:
            body = {
                'model': model,
                'messages': [{'role': 'user', 'content': prompt}],
                'temperature': GROQ_TEMPERATURE,
                'top_p': 1,
                # gpt-oss is a reasoning model: leave room for reasoning tokens before the answer
                'max_tokens': 800 if model.startswith('openai/') else 120,
            }
            if model.startswith('openai/'):
                body['reasoning_effort'] = 'low'
            r = httpx.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'},
                json=body,
                timeout=20,
            )
            if r.status_code == 200:
                text = r.json()['choices'][0]['message']['content'].strip().strip('"').strip()
                if text and '\n' not in text and len(text) < 240:
                    return text, f'groq:{model}', ''
                last_err = f'{model}: empty or too long output'
            else:
                last_err = f'{model} HTTP {r.status_code}: {r.text[:150]}'
        except Exception as e:
            last_err = f'{model}: {e}'

    print(f'[Daily] Groq failed: {last_err}', flush=True)
    return fallback, 'fallback', last_err


def _ai_intro(name, titles):
    return _generate_intro(name, titles)[0]


# ---------- email HTML ----------

def _item_card(i):
    url = f"{SITE_URL}/watch/{i['type']}/{i['id']}?utm_source=email&utm_medium=daily"
    rating = f"&#9733; {i['rating']:.1f}" if i['rating'] else ''
    year = f" &middot; {i['year']}" if i['year'] else ''
    kind = 'TV Show' if i['type'] == 'tv' else 'Movie'
    return (
        f'<td width="50%" valign="top" style="padding:8px;">'
        f'<div style="background:#1a1d3a;border-radius:16px;overflow:hidden;">'
        f'<img src="{i["poster"]}" width="100%" alt="{escape(i["title"])}" style="display:block;width:100%;height:auto;border:0;" />'
        f'<div style="padding:12px 12px 14px;">'
        f'<div style="font-size:11px;font-weight:700;color:#a5b4fc;text-transform:uppercase;letter-spacing:1px;">{kind}</div>'
        f'<div style="font-size:14px;font-weight:700;color:#f1f5f9;margin-top:4px;line-height:1.3;">{escape(i["title"])}</div>'
        f'<div style="font-size:12px;color:#94a3b8;margin-top:4px;">{rating}{year}</div>'
        f'<a href="{url}" style="display:block;margin-top:12px;text-align:center;background:#6366f1;color:#ffffff;'
        f'text-decoration:none;font-weight:800;font-size:13px;padding:10px;border-radius:10px;">Watch now &rarr;</a>'
        f'</div></div></td>'
    )


def _email_html(name, intro, items, unsubscribe_url):
    rows = []
    for s in range(0, len(items), 2):
        cells = [_item_card(i) for i in items[s:s + 2]]
        if len(cells) < 2:
            cells.append('<td width="50%"></td>')
        rows.append(f'<tr>{"".join(cells)}</tr>')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#070812;font-family:'Segoe UI',Arial,Helvetica,sans-serif;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">Your watch list is ready when you are</div>
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" bgcolor="#070812" style="background:#070812;padding:28px 0;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" role="presentation" bgcolor="#0f1124" style="width:600px;max-width:600px;background:#0f1124;border-radius:22px;overflow:hidden;border:1px solid #1e2040;">
  <tr><td bgcolor="#6366f1" style="background:#6366f1;background-image:linear-gradient(135deg,#6366f1 0%,#a855f7 55%,#ec4899 100%);padding:28px;">
    <div style="font-size:11px;letter-spacing:3px;text-transform:uppercase;color:#e0e7ff;font-weight:700;">Your watch list</div>
    <div style="font-size:30px;font-weight:900;color:#ffffff;margin-top:8px;">MovieSphere</div>
  </td></tr>
  <tr><td style="padding:26px 28px 6px;">
    <div style="border-left:3px solid #a855f7;padding:4px 0 4px 16px;color:#e2e8f0;font-size:17px;line-height:1.6;font-style:italic;">{escape(intro)}</div>
  </td></tr>
  <tr><td style="padding:14px 20px 8px;">
    <table width="100%" cellpadding="0" cellspacing="0" role="presentation">{"".join(rows)}</table>
  </td></tr>
  <tr><td align="center" style="padding:14px 28px 6px;">
    <a href="{SITE_URL}/watch_later?utm_source=email&utm_medium=daily" bgcolor="#1e2040"
       style="display:inline-block;padding:12px 28px;border-radius:12px;background:#1e2040;color:#c7d2fe;text-decoration:none;font-weight:700;font-size:14px;">Open my watch list</a>
  </td></tr>
  <tr><td align="center" style="padding:22px 28px 26px;font-size:11px;color:#6b7280;line-height:1.7;border-top:1px solid #1e2040;">
    You're getting this daily because you have items in your watch list.<br/>
    <a href="{unsubscribe_url}" style="color:#818cf8;">Stop daily watch list emails</a>
  </td></tr>
</table></td></tr></table>
</body></html>'''


# ---------- sending ----------

def _send(to, subject, html):
    try:
        r = httpx.post(
            'https://api.brevo.com/v3/smtp/email',
            headers={'api-key': BREVO_API_KEY, 'accept': 'application/json', 'content-type': 'application/json'},
            json={'sender': {'name': 'MovieSphere', 'email': EMAIL_USER}, 'to': [{'email': to}],
                  'subject': subject, 'htmlContent': html,
                  'textContent': f'Your watch list is waiting: {SITE_URL}/watch_later'},
            timeout=15,
        )
        return r.status_code in (200, 201), r.text[:200]
    except Exception as e:
        return False, str(e)


# ---------- opt-outs ----------

def _daily_token(uid):
    return hmac.new(CRON_SECRET_KEY.encode(), f'daily:{uid}'.encode(), hashlib.sha256).hexdigest()[:32]


def _daily_unsub_url(uid):
    return f'{API_URL}/MovieSphere/daily/unsubscribe?uid={uid}&token={_daily_token(uid)}'


def _daily_opted_out(c):
    r = c.get(f'{REST}/daily_unsubscribes', headers=HEADERS, params={'select': 'user_id'})
    return {row['user_id'] for row in r.json()} if r.status_code == 200 else set()


def _display_name(user):
    meta = user.get('user_metadata') or {}
    return meta.get('username') or meta.get('full_name') or ''


# ---------- endpoints ----------

@daily_app.api_route('/MovieSphere/daily/run', methods=['GET', 'POST'])
def run_daily(key: str = Query(...), test_email: str | None = Query(default=None), uid: str | None = Query(default=None)):
    """Called by cron once a day. Sends each user their watch list. Use test_email + uid to test one user."""
    if key != CRON_SECRET_KEY:
        raise HTTPException(status_code=403, detail='Invalid key')
    if not (BREVO_API_KEY and EMAIL_USER):
        raise HTTPException(status_code=500, detail='Email is not configured (BREVO_API_KEY / EMAIL_USER)')

    if test_email:
        if not uid:
            raise HTTPException(status_code=400, detail='Pass uid of the user to preview')
        with httpx.Client(timeout=20) as c:
            items = _watch_list(c, uid)
        if not items:
            return {'test_sent': False, 'detail': 'This user has an empty watch list'}
        intro, source, ai_error = _generate_intro('', [i['title'] for i in items])
        ok, detail = _send(test_email, f'🍿 {len(items)} picks waiting in your watch list',
                           _email_html('', intro, items, _daily_unsub_url(uid)))
        if not ok:
            raise HTTPException(status_code=502, detail=f'Brevo error: {detail}')
        return {'test_sent': True, 'to': test_email, 'intro': intro, 'intro_source': source, 'ai_error': ai_error}

    day_key = 'daily-' + date.today().isoformat()
    with httpx.Client(timeout=20) as c:
        state = _get_state(c, day_key)
        if state['done']:
            return {'day': day_key, 'status': 'already_sent'}
        users = _all_users(c)
        skip = _daily_opted_out(c)

    recipients = [u for u in users if u['id'] not in skip]
    offset = state['next_offset']
    batch = recipients[offset:offset + BATCH_SIZE]

    sent = failed = empty = 0
    with httpx.Client(timeout=20) as c:
        for u in batch:
            items = _watch_list(c, u['id'])
            if not items:
                empty += 1
                continue
            name = _display_name(u)
            intro = _ai_intro(name, [i['title'] for i in items])
            html = _email_html(name, intro, items, _daily_unsub_url(u['id']))
            ok, detail = _send(u['email'], f'🍿 {len(items)} picks waiting in your watch list', html)
            if ok:
                sent += 1
            else:
                failed += 1
                print(f'[Daily] Failed for {u["id"]}: {detail}', flush=True)

    new_offset = offset + len(batch)
    done = new_offset >= len(recipients)
    with httpx.Client(timeout=20) as c:
        _save_state(c, day_key, new_offset, done)

    return {'day': day_key, 'total_recipients': len(recipients), 'sent': sent,
            'empty_watch_list': empty, 'failed': failed, 'next_offset': new_offset, 'done': done}


@daily_app.get('/MovieSphere/daily/unsubscribe', response_class=HTMLResponse)
def daily_unsubscribe(uid: str, token: str):
    if not hmac.compare_digest(token, _daily_token(uid)):
        return HTMLResponse('<h3 style="font-family:Arial">This link is invalid.</h3>', status_code=400)
    with httpx.Client(timeout=15) as c:
        c.post(
            f'{REST}/daily_unsubscribes',
            headers={**HEADERS, 'Prefer': 'resolution=ignore-duplicates,return=minimal'},
            params={'on_conflict': 'user_id'},
            json={'user_id': uid},
        )
    return HTMLResponse(
        '<html><body style="background:#0b0d17;color:#e2e8f0;font-family:Arial;text-align:center;padding:60px 20px;">'
        '<h2>Daily emails turned off</h2><p>You will no longer get daily watch list emails.</p>'
        f'<a href="{SITE_URL}" style="color:#818cf8;">Back to MovieSphere</a></body></html>'
    )
