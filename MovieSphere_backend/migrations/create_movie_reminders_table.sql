create table if not exists public.movie_reminders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  media_id integer not null,
  media_type text not null check (media_type in ('movie', 'tv')),
  title text not null,
  poster_url text,
  release_date date not null,
  notify_at timestamptz not null,
  sent boolean not null default false,
  created_at timestamptz not null default now(),
  unique (user_id, media_id, media_type)
);

create index if not exists movie_reminders_due_idx on public.movie_reminders (sent, notify_at);
