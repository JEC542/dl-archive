-- ============================================================================
-- DL archive — timestamp provenance migration
-- Target: Supabase kcyzvdrtjjshcckosjeb, table dl_raw_posts
-- Run in the Supabase SQL editor (DDL — PostgREST/service-role key cannot do this).
--
-- Contract (from reports/timestamp_provenance_audit.md, commit a6523a8):
--   * Store truth once, as UTC, in a NEW column. Never touch raw create_timestamp.
--   * Do NOT re-parse raw_html. This is a zone re-stamp over stored values only.
--   * Regime is decided by wayback_ts vs the July-2021 cutover, NOT by midnight-ness.
--   * clock rows (captured >= 2021-08-01): shift by removing the ET offset Writer B applied.
--   * day_only rows (captured < 2021-07-01): already correct UTC dates — DO NOT SHIFT.
--   * July-2021 band (0.85%): per-row tiebreak on midnight-ness.
--   * null create_timestamp (22.58%, clustered): stays null, precision null, excluded from dl_dateable.
--
-- Transform direction (CC Job-0 gate: the brief's original direction was INVERTED and is
-- corrected here). Writer B stored a wall clock it labelled America/New_York, making the
-- stored UTC value 4h late (EDT) / 5h late (EST). To recover true UTC:
--     create_timestamp AT TIME ZONE 'America/New_York'   -- render back the naive ET wall clock
--                      AT TIME ZONE 'UTC'                 -- relabel that wall clock as UTC
-- Postgres applies America/New_York's own DST rules per-date; nothing is hardcoded.
-- Verified against audit rows 35000547 (03:46 UTC) and 31100198 (15:59 UTC, +15.8 min).
--
-- Idempotent: uses IF NOT EXISTS / CREATE OR REPLACE; the UPDATEs are safe to re-run.
-- Run top to bottom. Steps 5 and 6 are self-verifying and RAISE EXCEPTION on any mismatch,
-- which rolls the transaction back — nothing is left half-applied.
-- ============================================================================

BEGIN;

-- Cutover boundaries (kept inline as literals so there is no config drift):
--   day_only  : wayback_ts <  2021-07-01
--   july band : 2021-07-01 <= wayback_ts < 2021-08-01
--   clock     : wayback_ts >= 2021-08-01

-- ---------------------------------------------------------------------------
-- STEP 1 — DDL: corrected column + precision flag (raw create_timestamp untouched)
-- ---------------------------------------------------------------------------
ALTER TABLE dl_raw_posts
  ADD COLUMN IF NOT EXISTS create_timestamp_utc timestamptz;

ALTER TABLE dl_raw_posts
  ADD COLUMN IF NOT EXISTS timestamp_precision text;

-- Constrain the flag to the three legal values (plus NULL for undateable rows).
ALTER TABLE dl_raw_posts
  DROP CONSTRAINT IF EXISTS dl_raw_posts_timestamp_precision_chk;
ALTER TABLE dl_raw_posts
  ADD CONSTRAINT dl_raw_posts_timestamp_precision_chk
  CHECK (timestamp_precision IN ('clock','day_only') OR timestamp_precision IS NULL);

-- ---------------------------------------------------------------------------
-- STEP 2 — CLOCK rows: captured >= 2021-08-01. Remove the ET offset -> true UTC.
--   This is the ONLY bucket whose create_timestamp_utc differs from the stored value.
--   Guard `create_timestamp IS NOT NULL` keeps nulls out (they get precision NULL, never a value).
-- ---------------------------------------------------------------------------
UPDATE dl_raw_posts
SET create_timestamp_utc =
      (create_timestamp AT TIME ZONE 'America/New_York') AT TIME ZONE 'UTC',
    timestamp_precision = 'clock'
WHERE create_timestamp IS NOT NULL
  AND wayback_ts >= TIMESTAMPTZ '2021-08-01 00:00:00+00';

-- ---------------------------------------------------------------------------
-- STEP 3 — DAY_ONLY rows: captured < 2021-07-01. Already correct UTC dates.
--   Copy the stored value UNCHANGED (no shift). Flag day_only.
--   (Writer A stamped these midnight UTC from an MM/DD/YYYY parse; the UTC date is right,
--    there is no clock to correct, and shifting them would move each to the previous day.)
-- ---------------------------------------------------------------------------
UPDATE dl_raw_posts
SET create_timestamp_utc = create_timestamp,
    timestamp_precision = 'day_only'
WHERE create_timestamp IS NOT NULL
  AND wayback_ts < TIMESTAMPTZ '2021-07-01 00:00:00+00';

-- ---------------------------------------------------------------------------
-- STEP 4 — JULY-2021 band: 2021-07-01 <= capture < 2021-08-01 (0.85%). Per-row tiebreak.
--   A post-cutover row CAN legitimately store as midnight UTC (rendered clock was 19:00/20:00),
--   so midnight-ness alone is not proof of day_only. Within this narrow band we tiebreak:
--     * stored value is exactly midnight UTC  -> treat as day_only (pre-template render), copy unchanged.
--     * stored value has a real time-of-day    -> treat as clock, apply the ET->UTC correction.
--   Band is small enough (29,638 rows) that either assignment cannot materially move results.
-- ---------------------------------------------------------------------------
UPDATE dl_raw_posts
SET create_timestamp_utc =
      CASE
        WHEN (create_timestamp AT TIME ZONE 'UTC')::time = TIME '00:00:00'
          THEN create_timestamp                                   -- midnight -> day_only, unchanged
        ELSE (create_timestamp AT TIME ZONE 'America/New_York') AT TIME ZONE 'UTC'  -- real clock -> correct
      END,
    timestamp_precision =
      CASE
        WHEN (create_timestamp AT TIME ZONE 'UTC')::time = TIME '00:00:00'
          THEN 'day_only'
        ELSE 'clock'
      END
WHERE create_timestamp IS NOT NULL
  AND wayback_ts >= TIMESTAMPTZ '2021-07-01 00:00:00+00'
  AND wayback_ts <  TIMESTAMPTZ '2021-08-01 00:00:00+00';

-- STEP 4b — safety net: any dateable row with a NULL wayback_ts would be un-bucketable.
-- The audit proved this population is exactly zero; this UPDATE should touch 0 rows.
-- If it ever touches >0, STEP 5's reconciliation will catch the shortfall and abort.
-- (No action taken here — left unbucketed so the reconciliation fails loudly rather than
--  silently guessing a regime for a row the audit says cannot exist.)

-- ---------------------------------------------------------------------------
-- STEP 5 — Reconciliation gate (self-verifying; aborts the whole migration on any mismatch)
-- ---------------------------------------------------------------------------
DO $$
DECLARE
  total          bigint;
  null_ct        bigint;
  clock_ct       bigint;
  dayonly_ct     bigint;
  utc_populated  bigint;
  utc_missing    bigint;   -- non-null create_timestamp but create_timestamp_utc still null
  bad_flag       bigint;   -- precision set without a value, or value without a precision
BEGIN
  SELECT count(*)                                        INTO total       FROM dl_raw_posts;
  SELECT count(*) FILTER (WHERE create_timestamp IS NULL) INTO null_ct    FROM dl_raw_posts;
  SELECT count(*) FILTER (WHERE timestamp_precision = 'clock')    INTO clock_ct   FROM dl_raw_posts;
  SELECT count(*) FILTER (WHERE timestamp_precision = 'day_only') INTO dayonly_ct FROM dl_raw_posts;
  SELECT count(*) FILTER (WHERE create_timestamp_utc IS NOT NULL) INTO utc_populated FROM dl_raw_posts;
  SELECT count(*) FILTER (WHERE create_timestamp IS NOT NULL
                            AND create_timestamp_utc IS NULL)      INTO utc_missing FROM dl_raw_posts;
  SELECT count(*) FILTER (WHERE (timestamp_precision IS NOT NULL) <> (create_timestamp_utc IS NOT NULL))
                                                                   INTO bad_flag   FROM dl_raw_posts;

  RAISE NOTICE 'total=%  null=%  clock=%  day_only=%  utc_populated=%  utc_missing=%  bad_flag=%',
    total, null_ct, clock_ct, dayonly_ct, utc_populated, utc_missing, bad_flag;

  -- Corpus size and the known null count (audit: 786,972 nulls, 3,485,711 total).
  IF total <> 3485711 THEN
    RAISE EXCEPTION 'corpus size % <> expected 3485711', total;
  END IF;
  IF null_ct <> 786972 THEN
    RAISE EXCEPTION 'null create_timestamp count % <> expected 786972', null_ct;
  END IF;

  -- Every dateable row must have been bucketed: no non-null row left without a UTC value.
  IF utc_missing <> 0 THEN
    RAISE EXCEPTION 'ERROR: % dateable rows have no create_timestamp_utc (unbucketed — likely a NULL wayback_ts row the audit said should not exist)', utc_missing;
  END IF;

  -- Flag and value must be present together or absent together.
  IF bad_flag <> 0 THEN
    RAISE EXCEPTION 'ERROR: % rows have precision/value mismatch', bad_flag;
  END IF;

  -- The populated UTC count must equal the non-null create_timestamp count exactly (zero delta).
  IF utc_populated <> (total - null_ct) THEN
    RAISE EXCEPTION 'ERROR: create_timestamp_utc populated=% <> non-null create_timestamp=%',
      utc_populated, (total - null_ct);
  END IF;

  -- clock + day_only must sum to the non-null population (no third live bucket).
  IF (clock_ct + dayonly_ct) <> (total - null_ct) THEN
    RAISE EXCEPTION 'ERROR: clock(%) + day_only(%) <> non-null(%)',
      clock_ct, dayonly_ct, (total - null_ct);
  END IF;

  RAISE NOTICE 'RECONCILIATION PASSED — zero delta, all buckets accounted for.';
END $$;

-- ---------------------------------------------------------------------------
-- STEP 6 — Spot-check the transform against the audit's two worked examples.
--   Only runs the check if the rows are present; aborts if a present row is wrong.
-- ---------------------------------------------------------------------------
DO $$
DECLARE
  v_nov timestamptz;
  v_jun timestamptz;
BEGIN
  SELECT create_timestamp_utc INTO v_nov FROM dl_raw_posts WHERE record_id = 35000547;
  IF v_nov IS NOT NULL AND v_nov <> TIMESTAMPTZ '2024-11-19 03:46:00+00' THEN
    RAISE EXCEPTION 'ERROR: rid 35000547 corrected to % (expected 2024-11-19 03:46 UTC)', v_nov;
  END IF;

  SELECT create_timestamp_utc INTO v_jun FROM dl_raw_posts WHERE record_id = 31100198;
  IF v_jun IS NOT NULL AND v_jun <> TIMESTAMPTZ '2022-06-25 15:59:00+00' THEN
    RAISE EXCEPTION 'ERROR: rid 31100198 corrected to % (expected 2022-06-25 15:59 UTC)', v_jun;
  END IF;

  RAISE NOTICE 'SPOT-CHECK PASSED (or rows absent) — nov=%  jun=%', v_nov, v_jun;
END $$;

-- ---------------------------------------------------------------------------
-- STEP 7 — Dateable view. Includes day_only rows (they ARE dateable — to the day).
--   Downstream day-granularity work uses this view; the timestamp_precision flag,
--   NOT the view, is what protects against treating a day_only midnight as a real clock.
--   (The 22.58% null block is excluded automatically by the NOT NULL predicate.)
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW dl_dateable AS
SELECT *
FROM dl_raw_posts
WHERE create_timestamp_utc IS NOT NULL;

-- Optional index to keep the view and any date-anchored queries fast.
CREATE INDEX IF NOT EXISTS idx_dl_create_ts_utc
  ON dl_raw_posts (create_timestamp_utc)
  WHERE create_timestamp_utc IS NOT NULL;

COMMIT;

-- ============================================================================
-- POST-RUN: expected NOTICE output
--   total=3485711  null=786972  clock≈1721159(+july clock share)  day_only≈947942(+july midnight share)
--   utc_missing=0  bad_flag=0
--   RECONCILIATION PASSED
--   SPOT-CHECK PASSED
-- The exact clock/day_only split depends only on the July-2021 band tiebreak (±29,638 rows);
-- clock+day_only always equals 2,698,739.
-- ============================================================================
