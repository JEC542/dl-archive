-- Phase 2 spike schema — run in Supabase SQL editor for project kcyzvdrtjjshcckosjeb

create extension if not exists vector;

-- Sampled posts with embeddings
create table if not exists dl_sample_embeddings (
  record_id        bigint primary key,
  thread_id        bigint,
  create_timestamp timestamptz,
  year             int,
  clean_body       text,          -- cleaned text that was embedded
  embedding        vector(1536)   -- OpenAI text-embedding-3-small
);

create index if not exists idx_dl_sample_year on dl_sample_embeddings(year);

-- Named entities from spaCy pass over sample
create table if not exists dl_sample_entities (
  entity  text,
  type    text,   -- PERSON, ORG, WORK_OF_ART, etc.
  count   int,
  primary key (entity, type)
);

-- Cluster labels from Claude
create table if not exists dl_sample_clusters (
  cluster_id        int primary key,
  label             text,
  description       text,
  kind              text,   -- 'subject' | 'dl-native' | 'bit-persona'
  size              int,
  sample_record_ids bigint[]
);
