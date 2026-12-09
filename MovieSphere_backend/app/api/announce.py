from html import escape

import httpx
from fastapi import APIRouter, HTTPException, Query

from app.core.config import CRON_SECRET_KEY
from app.api.digest import (
    BREVO_API_KEY, EMAIL_USER, SITE_URL, REST, HEADERS,
    _all_users, _get_state, _save_state, _opted_out, _unsub_url,
)

announce_app = APIRouter()
BATCH_SIZE = 20


def _html(title, body, button_text, button_url, unsubscribe_url):
    paragraphs = ''.join(
        f'<p style="margin:0 0 14px;color:#cbd5e1;font-size:15px;line-height:1.7;">{escape(p.strip())}</p>'
        for p in body.split('\n') if p.strip()
    )
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#070812;font-family:'Segoe UI',Arial,Helvetica,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" bgcolor="#070812" style="background:#070812;padding:28px 0;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" role="presentation" bgcolor="#0f1124" style="width:600px;max-width:600px;background:#0f1124;border-radius:22px;overflow:hidden;border:1px solid #1e2040;">
  <tr><td bgcolor="#6366f1" style="background:#6366f1;background-image:linear-gradient(135deg,#6366f1 0%,#a855f7 55%,#ec4899 100%);padding:30px 28px;">
    <div style="font-size:11px;letter-spacing:3px;text-transform:uppercase;color:#e0e7ff;font-weight:700;">New on MovieSphere</div>
    <div style="font-size:28px;font-weight:900;color:#ffffff;margin-top:8px;line-height:1.2;">{escape(title)}</div>
  </td></tr>
  <tr><td style="padding:28px 28px 8px;">{paragraphs}</td></tr>
  <tr><td align="center" style="padding:14px 28px 10px;">
    <a href="{escape(button_url)}" bgcolor="#6366f1"
       style="display:inline-block;padding:15px 36px;border-radius:14px;background:#6366f1;color:#ffffff;text-decoration:none;font-weight:800;font-size:15px;">
       {escape(button_text)} &rarr;
    </a>
  </td></tr>
  <tr><td align="center" style="padding:22px 28px 26px;font-size:11px;color:#6b7280;line-height:1.7;border-top:1px solid #1e2040;">
    You're getting this because you have a MovieSphere account.<br/>
    <a href="{unsubscribe_url}" style="color:#818cf8;">Unsubscribe from these emails</a>
  </td></tr>
</table></td></tr></table>
</body></html>'''


def _send(to, subject, html):
    try:
        r = httpx.post(
            'https://api.brevo.com/v3/smtp/email',
            headers={'api-key': BREVO_API_KEY, 'accept': 'application/json', 'content-type': 'application/json'},
            json={'sender': {'name': 'MovieSphere', 'email': EMAIL_USER}, 'to': [{'email': to}],
                  'subject': subject, 'htmlContent': html,
                  'textContent': f'Open MovieSphere to see what is new: {SITE_URL}'},
            timeout=15,
        )
        return r.status_code in (200, 201), r.text[:200]
    except Exception as e:
        return False, str(e)


@announce_app.get('/MovieSphere/announce/send')
def send_announcement(
    key: str = Query(...),
    slug: str = Query(..., description='Unique id for this announcement, e.g. watchlist-v2'),
    subject: str = Query(...),
    title: str = Query(...),
    body: str = Query(...),
    button_text: str = Query(default='See what is new'),
    button_url: str = Query(default=SITE_URL),
    test_email: str | None = Query(default=None),
):
    """Sends an update email to all users (respects unsubscribes). Call again until done is true."""
    if key != CRON_SECRET_KEY:
        raise HTTPException(status_code=403, detail='Invalid key')
    if not (BREVO_API_KEY and EMAIL_USER):
        raise HTTPException(status_code=500, detail='Email is not configured')

    if test_email:
        ok, detail = _send(test_email, subject, _html(title, body, button_text, button_url, _unsub_url('test')))
        if not ok:
            raise HTTPException(status_code=502, detail=f'Brevo error: {detail}')
        return {'test_sent': True, 'to': test_email}

    state_key = f'announce-{slug}'
    with httpx.Client(timeout=20) as c:
        state = _get_state(c, state_key)
        if state['done']:
            return {'slug': slug, 'status': 'already_sent'}
        users = _all_users(c)
        skip = _opted_out(c)

    recipients = [u for u in users if u['id'] not in skip]
    offset = state['next_offset']
    batch = recipients[offset:offset + BATCH_SIZE]

    sent = failed = 0
    for u in batch:
        html = _html(title, body, button_text, button_url, _unsub_url(u['id']))
        ok, detail = _send(u['email'], subject, html)
        if ok:
            sent += 1
        else:
            failed += 1
            print(f'[Announce] Failed for {u["id"]}: {detail}', flush=True)

    new_offset = offset + len(batch)
    done = new_offset >= len(recipients)
    with httpx.Client(timeout=20) as c:
        _save_state(c, state_key, new_offset, done)

    return {'slug': slug, 'total_recipients': len(recipients), 'sent': sent, 'failed': failed,
            'next_offset': new_offset, 'done': done}
