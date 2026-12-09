import re

import httpx
from fastapi import APIRouter, HTTPException, Response

from app.core.config import TMDB_API_KEY, SUPABASE_URL, SUPABASE_KEY

reviews_app = APIRouter()

EXCERPT_CHARS = 280
SB_HEADERS = {'apikey': SUPABASE_KEY, 'Authorization': f'Bearer {SUPABASE_KEY}'}


def _clean(text):
    text = re.sub(r'<[^>]+>', ' ', text or '')     # remove HTML tags
    text = re.sub(r'https?://\S+', ' ', text)      # remove raw links
    return re.sub(r'\s+', ' ', text).strip()        # collapse whitespace


def _excerpt(text):
    text = _clean(text)
    if len(text) <= EXCERPT_CHARS:
        return text
    return text[:EXCERPT_CHARS].rsplit(' ', 1)[0] + '…'


def _avatar(path):
    if not path:
        return ''
    if path.startswith('/https'):
        return path[1:]
    return f'https://image.tmdb.org/t/p/w45{path}'


def _display_name(raw):
    name = (raw or '').strip()
    if not name or '@' in name:          # never show an email address
        return 'MovieSphere user'
    return name


def _tmdb_reviews(media_type, item_id):
    try:
        r = httpx.get(
            f'https://api.themoviedb.org/3/{media_type}/{item_id}/reviews',
            params={'api_key': TMDB_API_KEY, 'language': 'en-US', 'page': 1},
            timeout=10,
        )
    except Exception:
        return []
    if r.status_code != 200:
        return []

    items = []
    for rv in r.json().get('results') or []:
        if not _clean(rv.get('content')):
            continue
        details = rv.get('author_details') or {}
        items.append({
            'author': rv.get('author') or details.get('username') or 'Anonymous',
            'avatar': _avatar(details.get('avatar_path')),
            'rating': details.get('rating'),
            'created_at': (rv.get('created_at') or '')[:10],
            'excerpt': _excerpt(rv.get('content')),
            'source': 'TMDB',
        })
    return items


def _member_reviews(media_type, item_id):
    try:
        r = httpx.get(
            f'{SUPABASE_URL}/rest/v1/comments',
            headers=SB_HEADERS,
            params={
                'movie_id': f'eq.{item_id}',
                'media_type': f'eq.{media_type}',
                'select': 'username,rating,comment,created_at',
                'order': 'created_at.desc',
                'limit': '50',
            },
            timeout=8,
        )
    except Exception:
        return []
    if r.status_code != 200:
        return []

    items = []
    for row in r.json():
        text = _clean(row.get('comment'))
        rating = row.get('rating')
        if not text and not rating:
            continue
        items.append({
            'author': _display_name(row.get('username')),
            'avatar': '',
            'rating': rating,
            'created_at': (row.get('created_at') or '')[:10],
            'excerpt': _excerpt(text) if text else 'Rated this title.',
            'source': 'MovieSphere',
        })
    return items


@reviews_app.get('/MovieSphere/reviews/{media_type}/{item_id}')
def get_reviews(media_type: str, item_id: int, response: Response):
    """Top 10 reviews: TMDB reviews and MovieSphere user reviews, mixed by rating then date."""
    if media_type not in ('movie', 'tv'):
        raise HTTPException(status_code=400, detail='Invalid media type')

    items = _tmdb_reviews(media_type, item_id) + _member_reviews(media_type, item_id)
    items.sort(key=lambda x: (x['rating'] or 0, x['created_at']), reverse=True)

    # Short cache so a new user review shows up within about a minute
    response.headers['Cache-Control'] = 'public, s-maxage=60, stale-while-revalidate=300'
    return {'MovieSphere': items[:10]}
