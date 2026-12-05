create table if not exists public.digest_unsubscribes (
  user_id uuid primary key references auth.users (id) on delete cascade,
  created_at timestamptz not null default now()
);

create table if not exists public.digest_state (
  week text primary key,
  next_offset integer not null default 0,
  done boolean not null default false,
  updated_at timestamptz not null default now()
);
