# Hanukkah (25 Kislev) by the arithmetic Hebrew calendar (Reingold & Dershowitz). R.D. == Python ordinal.
import datetime as d
EPOCH = -1373427
def elapsed(y):
    m = (235*y - 234)//19; parts = 12084 + 13753*m; day = m*29 + parts//25920
    return day + 1 if (3*(day+1)) % 7 < 3 else day
def corr(y):
    a, b, c = elapsed(y-1), elapsed(y), elapsed(y+1)
    return 2 if c - b == 356 else 1 if b - a == 382 else 0
def new_year(y): return EPOCH + elapsed(y) + corr(y)
def kislev25(gy):
    y = gy + 3761; n = new_year(y + 1) - new_year(y)
    heshvan = 30 if n % 10 == 5 else 29
    return d.date.fromordinal(new_year(y) + 30 + heshvan + 24)
def windows(y0=1998, y1=2026):
    # first candle the evening before 25 Kislev; eighth day ends 2 Kislev/Tevet = 25 Kislev + 7
    return {y: (kislev25(y) - d.timedelta(days=1), kislev25(y) + d.timedelta(days=7)) for y in range(y0, y1+1)}
if __name__ == "__main__":
    for y, (a, b) in windows().items(): print(y, a, b)
