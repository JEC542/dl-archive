# ─────────────────────────────────────────────────────────────────────────────
# STALL WATCHDOG + THROUGHPUT-BUDGET RESILIENCE
# Drop-in for any long-running fetch/ingest loop. Prevention (caffeinate, smaller
# batch) is separate — this is RECOVERY: survive drops gracefully, and if the job
# ever hangs, DIE CLEAN so the manifest checkpoint resumes instead of limping
# silently till morning.
#
# Run the process itself under:  caffeinate -i python3 spike_seeded.py
# (prevention). Everything below is the recovery layer that must exist REGARDLESS.
# ─────────────────────────────────────────────────────────────────────────────
import time, sys

# ---- config -----------------------------------------------------------------
STALL_TIMEOUT_S      = 600      # die if progress counter hasn't advanced in 10 min
MIN_THROUGHPUT_RPM   = 100      # die if rolling rows/min falls below this
THROUGHPUT_WINDOW_S  = 300      # window over which throughput is measured (5 min)
RETRY_BUDGET         = 200      # total retries allowed across the WHOLE run, not per-fetch
HEARTBEAT_EVERY_S    = 60       # emit a heartbeat line at least this often
# -----------------------------------------------------------------------------

class RunHealth:
    """Trigger-independent resilience: detects STALL and DEGRADATION, not just
    hard outage. A hang is treated as a failure (exit 1) so the checkpoint resumes."""
    def __init__(self, total_target=None):
        now = time.time()
        self.start = now
        self.last_progress_ts = now
        self.last_progress_count = 0
        self.last_heartbeat = now
        self.window = []                       # (ts, cumulative_count) samples
        self.retries_used = 0
        self.total_target = total_target

    def note_progress(self, cumulative_count):
        """Call after EVERY successful batch, with the running total rows done."""
        now = time.time()
        if cumulative_count > self.last_progress_count:
            self.last_progress_ts = now
            self.last_progress_count = cumulative_count
        self.window.append((now, cumulative_count))
        # keep only the throughput window
        cutoff = now - THROUGHPUT_WINDOW_S
        self.window = [(t, c) for (t, c) in self.window if t >= cutoff]
        self._heartbeat(now, cumulative_count)
        self._check(now, cumulative_count)

    def note_retry(self, n=1):
        """Call each time a fetch is retried. Budget is CUMULATIVE across the run."""
        self.retries_used += n
        if self.retries_used > RETRY_BUDGET:
            self._die(f"retry budget exhausted: {self.retries_used} > {RETRY_BUDGET} "
                      f"(connection is degraded, not transiently flaky)")

    def _heartbeat(self, now, count):
        if now - self.last_heartbeat >= HEARTBEAT_EVERY_S:
            rpm = self._rpm(now)
            eta = ""
            if self.total_target and rpm > 0:
                remaining = max(0, self.total_target - count)
                eta = f" eta~{remaining/rpm:.0f}min"
            print(f"[heartbeat] {time.strftime('%H:%M:%S')} rows={count} "
                  f"rpm={rpm:.0f} retries={self.retries_used}{eta}", flush=True)
            self.last_heartbeat = now

    def _rpm(self, now):
        if len(self.window) < 2:
            return float('inf')                # not enough samples yet; don't trip
        (t0, c0), (t1, c1) = self.window[0], self.window[-1]
        dt = (t1 - t0) / 60.0
        return (c1 - c0) / dt if dt > 0 else float('inf')

    def _check(self, now, count):
        # STALL: counter frozen -> this is the failure that ate last night
        if now - self.last_progress_ts > STALL_TIMEOUT_S:
            self._die(f"STALL: no progress in {STALL_TIMEOUT_S}s "
                      f"(frozen at {count} rows). Dying clean so checkpoint resumes.")
        # DEGRADATION: limping-but-alive -> the state the '5 consecutive' rule missed
        rpm = self._rpm(now)
        # only judge throughput once the window is actually full
        if (now - self.window[0][0]) >= THROUGHPUT_WINDOW_S and rpm < MIN_THROUGHPUT_RPM:
            self._die(f"DEGRADED: throughput {rpm:.0f} rpm < {MIN_THROUGHPUT_RPM} over "
                      f"{THROUGHPUT_WINDOW_S}s. Connection limping; dying clean for resume.")

    def _die(self, reason):
        elapsed = (time.time() - self.start) / 60.0
        print(f"\n[FATAL] {reason}", flush=True)
        print(f"[FATAL] ran {elapsed:.1f}min, {self.last_progress_count} rows done, "
              f"{self.retries_used} retries used.", flush=True)
        print(f"[FATAL] Exit 1. Re-run the SAME command; manifest resumes from checkpoint.",
              flush=True)
        sys.exit(1)                            # CLEAN death -> resume works. Never hang.

# ─── usage sketch ────────────────────────────────────────────────────────────
# health = RunHealth(total_target=EXPECTED_ROWS)
# done = load_checkpoint()                     # resume from manifest, e.g. 450_000
# for page in pages_from(done):
#     for attempt in range(6):
#         try:
#             rows = fetch(page); break
#         except (ConnectionResetError, TimeoutError, Exception) as e:
#             health.note_retry()              # counts against the RUN budget
#             if attempt == 5:
#                 health._die(f"fetch failed 6x at page {page}: {e}")
#             time.sleep(min(15 * 2**attempt, 240))
#     write(rows); done += len(rows)
#     save_checkpoint(done)                    # checkpoint BEFORE note_progress
#     health.note_progress(done)               # may exit(1) clean on stall/degrade
# ─────────────────────────────────────────────────────────────────────────────
