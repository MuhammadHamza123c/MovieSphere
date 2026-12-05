from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, Response
from app.core.config import TMDB_API_KEY
import requests
import json as _json
from html import escape

og_app = APIRouter()
SITE = 'MovieSphere'
SITE_URL = 'https://movie-sphere-sigma.vercel.app'


def _safe_json_ld(obj):
    # Escape "<" so text inside the data can never close the <script> tag early
    return _json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c')


def _build_og_html(title, overview, poster_url, backdrop_url, detail_url, watch_url,
                   og_type, release_date='', rating='', genre_list=None):
    desc = (overview or '')[:300]
    image = poster_url or backdrop_url or f'{SITE_URL}/logo.png'
    genres = genre_list or []
    schema_type = 'Movie' if og_type == 'video.movie' else 'TVSeries'

    media_obj = {'@type': schema_type, 'name': title, 'description': desc,
                 'image': image, 'url': detail_url}
    if release_date:
        media_obj['datePublished' if schema_type == 'Movie' else 'startDate'] = release_date
    if rating:
        media_obj['aggregateRating'] = {'@type': 'AggregateRating', 'ratingValue': str(rating),
                                        'bestRating': '10', 'worstRating': '0',
                                        'itemReviewed': {'@type': schema_type, 'name': title}}
    if genres:
        media_obj['genre'] = genres[:3]
    json_ld = {'@context': 'https://schema.org', '@graph': [media_obj]}

    t = escape(title)
    d = escape(desc)
    poster_html = (f'<img src="{escape(poster_url)}" alt="{t} poster" width="500" />'
                   if poster_url else '')
    facts = []
    if release_date:
        facts.append(f'<li>Released: {escape(release_date)}</li>')
    if rating:
        facts.append(f'<li>Rating: {escape(str(rating))}/10</li>')
    if genres:
        facts.append(f'<li>Genres: {escape(", ".join(genres[:3]))}</li>')
    facts_html = '\n'.join(facts)

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t} - {SITE}</title>
<meta name="description" content="{d}" />
<meta name="robots" content="index, follow" />

<meta property="og:type" content="{escape(og_type)}" />
<meta property="og:url" content="{escape(detail_url)}" />
<meta property="og:title" content="{t}" />
<meta property="og:description" content="{d}" />
<meta property="og:image" content="{escape(image)}" />
<meta property="og:image:alt" content="{t} poster" />
<meta property="og:site_name" content="{SITE}" />
<meta property="og:locale" content="en_US" />

<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{t}" />
<meta name="twitter:description" content="{d}" />
<meta name="twitter:image" content="{escape(image)}" />

<script type="application/ld+json">
{_safe_json_ld(json_ld)}
</script>

<link rel="icon" href="{SITE_URL}/logo.png" />
<link rel="canonical" href="{escape(detail_url)}" />
<meta name="theme-color" content="#4f46e5" />
</head>
<body>
<main>
<h1>{t}</h1>
{poster_html}
<p>{d}</p>
<ul>
{facts_html}
</ul>
<p><a href="{escape(watch_url)}">Watch {t} on {SITE}</a></p>
</main>
</body>
</html>'''
    return HTMLResponse(content=html)


def _fetch_tmdb(kind, item_id):
    r = requests.get(
        f'https://api.themoviedb.org/3/{kind}/{item_id}',
        params={'api_key': TMDB_API_KEY, 'language': 'en-US'},
        timeout=8,
    )
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail='Not found')
    if not r.ok:
        raise HTTPException(status_code=502, detail='Upstream unavailable')
    return r.json()


@og_app.get('/MovieSphere/og/movie/{movie_id}')
def og_movie(movie_id: int):
    d = _fetch_tmdb('movie', movie_id)
    poster = f"https://image.tmdb.org/t/p/w500{d.get('poster_path')}" if d.get('poster_path') else ''
    backdrop = f"https://image.tmdb.org/t/p/w1280{d.get('backdrop_path')}" if d.get('backdrop_path') else ''
    rating = d.get('vote_average')

    return _build_og_html(
        d.get('title') or d.get('original_title') or 'Movie',
        d.get('overview') or '',
        poster, backdrop,
        f'{SITE_URL}/movie/{movie_id}',
        f'{SITE_URL}/watch/movie/{movie_id}',
        'video.movie',
        release_date=(d.get('release_date') or '')[:10],
        rating=str(round(rating, 1)) if rating else '',
        genre_list=[g.get('name', '') for g in (d.get('genres') or []) if g.get('name')],
    )


@og_app.get('/MovieSphere/og/tv/{tv_id}')
def og_tv(tv_id: int):
    d = _fetch_tmdb('tv', tv_id)
    poster = f"https://image.tmdb.org/t/p/w500{d.get('poster_path')}" if d.get('poster_path') else ''
    backdrop = f"https://image.tmdb.org/t/p/w1280{d.get('backdrop_path')}" if d.get('backdrop_path') else ''
    rating = d.get('vote_average')

    return _build_og_html(
        d.get('name') or d.get('original_name') or 'TV Show',
        d.get('overview') or '',
        poster, backdrop,
        f'{SITE_URL}/tv/{tv_id}',
        f'{SITE_URL}/watch/tv/{tv_id}',
        'video.tv_show',
        release_date=(d.get('first_air_date') or '')[:10],
        rating=str(round(rating, 1)) if rating else '',
        genre_list=[g.get('name', '') for g in (d.get('genres') or []) if g.get('name')],
    )


@og_app.get('/MovieSphere/sitemap.xml')
def sitemap():
    """Lists public movie and TV pages from TMDB popular/top-rated lists."""
    urls = {f'{SITE_URL}/': True}
    sources = [('movie', 'popular'), ('movie', 'top_rated'),
               ('tv', 'popular'), ('tv', 'top_rated')]
    for kind, list_name in sources:
        for page in range(1, 6):
            try:
                r = requests.get(
                    f'https://api.themoviedb.org/3/{kind}/{list_name}',
                    params={'api_key': TMDB_API_KEY, 'language': 'en-US', 'page': page},
                    timeout=8,
                )
            except requests.RequestException:
                break
            if not r.ok:
                break
            for item in r.json().get('results', []):
                if item.get('id'):
                    urls[f'{SITE_URL}/{kind}/{item["id"]}'] = True

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc in urls:
        lines.append(f'  <url><loc>{escape(loc)}</loc></url>')
    lines.append('</urlset>')

    return Response(
        content='\n'.join(lines),
        media_type='application/xml',
        headers={'Cache-Control': 'public, s-maxage=86400, stale-while-revalidate=604800'},
    )
