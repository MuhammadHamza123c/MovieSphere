import re

import httpx
from fastapi import APIRouter, HTTPException, Response

from app.core.config import TMDB_API_KEY

reviews_app = APIRouter()

EXCERPT_CHARS = 280


def _avatar(path):
    if not path:
        return ''
    if path.startswith('/https'):      # gravatar-style full URL
        return path[1:]
    return f'https://image.tmdb.org/t/p/w45{path}'


def _clean(text):
    text = re.sub(r'<[^>]+>', ' ', text)          # remove HTML tags like <a>
    text = re.sub(r'https?://\S+', ' ', text)    # remove raw links
    text = re.sub(r'\s+', ' ', text).strip()      # collapse whitespace and newlines
    return text


def _excerpt(text):
    text = _clean(text)
    if len(text) <= EXCERPT_CHARS:
        return text
    cut = text[:EXCERPT_CHARS].rsplit(' ', 1)[0]
    return cut + '…'


@reviews_app.get('/MovieSphere/reviews/{media_type}/{item_id}')
def get_reviews(media_type: str, item_id: int, response: Response):
    """Top 10 TMDB reviews (highest author rating first, then newest). Short excerpts with attribution."""
    if media_type not in ('movie', 'tv'):
        raise HTTPException(status_code=400, detail='Invalid media type')

    r = httpx.get(
        f'https://api.themoviedb.org/3/{media_type}/{item_id}/reviews',
        params={'api_key': TMDB_API_KEY, 'language': 'en-US', 'page': 1},
        timeout=10,
    )
    response.headers['Cache-Control'] = 'public, s-maxage=3600, stale-while-revalidate=86400'
    if r.status_code != 200:
        return {'MovieSphere': []}

    items = []
    for rv in r.json().get('results') or []:
        content = (rv.get('content') or '').strip()
        if not _clean(content):
            continue
        details = rv.get('author_details') or {}
        items.append({
            'author': rv.get('author') or details.get('username') or 'Anonymous',
            'avatar': _avatar(details.get('avatar_path')),
            'rating': details.get('rating'),
            'created_at': (rv.get('created_at') or '')[:10],
            'excerpt': _excerpt(content),
            'url': rv.get('url') or '',
        })

    items.sort(key=lambda x: (x['rating'] or 0, x['created_at']), reverse=True)
    return {'MovieSphere': items[:10]}
