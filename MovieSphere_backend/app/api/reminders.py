import json
from datetime import date, datetime, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.core.config import SUPABASE_URL, SUPABASE_KEY, CRON_SECRET_KEY, VAPID_PRIVATE_KEY
from app.core.auth import get_current_user

reminders_app = APIRouter()

# Hour (UTC) when the notification is sent on the release day.
# 4 UTC = 9:00 AM in Pakistan (PKT, UTC+5).
REMINDER_HOUR_UTC = 4

REST = f'{SUPABASE_URL}/rest/v1'
HEADERS = {
    'apikey': SUPABASE_KEY,
    'Authorization': f'Bearer {SUPABASE_KEY}',
    'Content-Type': 'application/json',
    'Prefer': 'return=representation',
}


class ReminderIn(BaseModel):
    media_id: int
    media_type: str
    title: str
    poster_url: str | None = None
    release_date: str  # YYYY-MM-DD


@reminders_app.get('/MovieSphere/reminders')
async def list_reminders(user=Depends(get_current_user)):
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(
            f'{REST}/movie_reminders',
            headers=HEADERS,
            params={
                'user_id': f'eq.{user.id}',
                'select': 'media_id,media_type,title,poster_url,release_date,notify_at,sent',
                'order': 'release_date.asc',
            },
        )
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail='Database error')
    return {'MovieSphere': r.json()}


@reminders_app.post('/MovieSphere/reminders')
async def add_reminder(body: ReminderIn, user=Depends(get_current_user)):
    if body.media_type not in ('movie', 'tv'):
        raise HTTPException(status_code=400, detail='Invalid media type')
    try:
        release = date.fromisoformat(body.release_date)
    except ValueError:
        raise HTTPException(status_code=400, detail='Invalid release_date')

    notify_at = datetime(release.year, release.month, release.day, REMINDER_HOUR_UTC, tzinfo=timezone.utc)
    row = {
        'user_id': user.id,
        'media_id': body.media_id,
        'media_type': body.media_type,
        'title': body.title,
        'poster_url': body.poster_url,
        'release_date': body.release_date,
        'notify_at': notify_at.isoformat(),
        'sent': False,
    }
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(
            f'{REST}/movie_reminders',
            headers={**HEADERS, 'Prefer': 'resolution=merge-duplicates,return=representation'},
            params={'on_conflict': 'user_id,media_id,media_type'},
            json=row,
        )
    if r.status_code not in (200, 201):
        raise HTTPException(status_code=502, detail=f'Database error: {r.text[:200]}')
    return {'status': 'saved'}


@reminders_app.delete('/MovieSphere/reminders/{media_type}/{media_id}')
async def remove_reminder(media_type: str, media_id: int, user=Depends(get_current_user)):
    async with httpx.AsyncClient(timeout=15) as client:
        await client.delete(
            f'{REST}/movie_reminders',
            headers=HEADERS,
            params={
                'user_id': f'eq.{user.id}',
                'media_id': f'eq.{media_id}',
                'media_type': f'eq.{media_type}',
            },
        )
    return {'status': 'removed'}


def _send_web_push(endpoint, p256dh, auth, payload):
    from pywebpush import webpush
    webpush(
        subscription_info={'endpoint': endpoint, 'keys': {'p256dh': p256dh, 'auth': auth}},
        data=json.dumps(payload),
        vapid_private_key=VAPID_PRIVATE_KEY,
        vapid_claims={'sub': 'mailto:hamza574656@gmail.com'},
    )


@reminders_app.api_route('/MovieSphere/reminders/run', methods=['GET', 'POST'])
async def run_reminders(key: str = Query(...)):
    """Called by an external cron every 15 minutes. Sends every reminder that is due."""
    if key != CRON_SECRET_KEY:
        raise HTTPException(status_code=403, detail='Invalid key')

    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(
            f'{REST}/movie_reminders',
            headers=HEADERS,
            params={'sent': 'eq.false', 'notify_at': f'lte.{now}', 'select': '*', 'limit': '200'},
        )
    due = r.json() if r.status_code == 200 else []

    delivered = 0
    failed = 0
    for rem in due:
        async with httpx.AsyncClient(timeout=15) as client:
            s = await client.get(
                f'{REST}/push_subscriptions',
                headers=HEADERS,
                params={'user_id': f'eq.{rem["user_id"]}', 'select': 'endpoint,p256dh_key,auth_key'},
            )
        subs = s.json() if s.status_code == 200 else []
        if not subs:
            # User has no active browser subscription yet; keep the reminder and retry next run.
            continue

        icon_emoji = '📺' if rem['media_type'] == 'tv' else '🎬'
        payload = {
            'title': f"{icon_emoji} {rem['title']} is out today!",
            'body': 'Tap to see details and start watching.',
            'icon': rem.get('poster_url') or '/logo.png',
            'data': {'url': f"/{rem['media_type']}/{rem['media_id']}"},
        }

        ok = 0
        for sub in subs:
            try:
                _send_web_push(sub['endpoint'], sub['p256dh_key'], sub['auth_key'], payload)
                ok += 1
            except Exception as e:
                failed += 1
                status = getattr(getattr(e, 'response', None), 'status_code', None)
                if status in (404, 410):
                    # Browser subscription no longer valid; remove it.
                    async with httpx.AsyncClient(timeout=15) as client:
                        await client.delete(
                            f'{REST}/push_subscriptions',
                            headers=HEADERS,
                            params={'endpoint': f'eq.{sub["endpoint"]}'},
                        )

        if ok > 0:
            delivered += ok
            async with httpx.AsyncClient(timeout=15) as client:
                await client.patch(
                    f'{REST}/movie_reminders',
                    headers=HEADERS,
                    params={'id': f'eq.{rem["id"]}'},
                    json={'sent': True},
                )

    return {'due': len(due), 'delivered': delivered, 'failed': failed}
