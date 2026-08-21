-- DataLounge Archive — initial schema
-- Run once in the Supabase SQL editor for project kcyzvdrtjjshcckosjeb

create table if not exists dl_raw_posts (
  record_id          bigint primary key,
  thread_id          bigint,
  parent_ref         text,
  author             text,
  body               text,
  subject            text,
  create_timestamp   timestamptz,
  posting_count      int,
  flag_score         int,
  mod_score_positive int,
  mod_score_negative int,
  permalink          text,
  url                text,
  wayback_url        text,
  wayback_ts         timestamptz,
  raw_html           text,
  scraped_at         timestamptz default now()
);

create index if not exists idx_dl_raw_thread on dl_raw_posts(thread_id);

create table if not exists dl_scrape_manifest (
  thread_id   bigint primary key,
  status      text,        -- 'done' | 'failed' | 'skipped'
  wayback_url text,
  wayback_ts  timestamptz,
  post_count  int,
  error       text,
  scraped_at  timestamptz default now()
);
