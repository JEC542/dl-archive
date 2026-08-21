-- Migration: add reply_position to dl_raw_posts
-- Safe to run multiple times (IF NOT EXISTS guard)

ALTER TABLE dl_raw_posts
  ADD COLUMN IF NOT EXISTS reply_position int;

-- Index helps if we later query by position
CREATE INDEX IF NOT EXISTS idx_dl_raw_posts_reply_position
  ON dl_raw_posts (reply_position);
