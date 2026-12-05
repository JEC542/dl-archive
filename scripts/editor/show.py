import json, sys
for slug in sys.argv[1:]:
    d = json.load(open(f"cache/shortlists/{slug}.json")); print(f"\n=== {slug} (pool {d['pool']})")
    for r in d["top"][:int(__import__('os').environ.get('N', 45))]:
        print(f"{r['thread_id']} | {r['date']} | {r['posts']:>4} | {r['title'][:70]} | {r['op'][:110]!r}")
    print("  -- excluded:", "; ".join(f"{r['title'][:40]} [{r['excluded'][0]}]" for r in d["excluded_top"][:6]))
