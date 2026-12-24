#!/usr/bin/env python3
"""BBL shop stock counter. Counts paid orders on every Payment Link of the current run, keeps the run to its cap,
and writes stock.json for the shop page ("18 of 30 left").
- Each link's own Stripe limit is set to (its own sales + what is left), so no single link can sell past the cap
  even between two runs of this script; at 0 left every link of the run is switched off.
Key: env STRIPE_KEY, else ~/.config/bbl/stripe_<mode>_key.   Usage: stripe_stock.py [test|live] [--cap N] [--run N] [--out FILE] [--dry]"""
import argparse, base64, json, os, sys, time, urllib.parse, urllib.request

a = argparse.ArgumentParser()
a.add_argument("mode", nargs="?", default="test"); a.add_argument("--cap", type=int, default=30)
a.add_argument("--run", default="1"); a.add_argument("--out", default="stock.json"); a.add_argument("--dry", action="store_true")
A = a.parse_args()
KEY = os.environ.get("STRIPE_KEY") or open(os.path.expanduser(f"~/.config/bbl/stripe_{A.mode}_key")).read().strip()
H = {"Authorization": "Basic " + base64.b64encode((KEY + ":").encode()).decode()}

def api(path, data=None):
    rq = urllib.request.Request("https://api.stripe.com/v1/" + path, urllib.parse.urlencode(data).encode() if data else None, H)
    for t in range(3):
        try: return json.load(urllib.request.urlopen(rq, timeout=30))
        except urllib.error.HTTPError as e:
            if e.code < 500: sys.exit(f"{path}: {e.read().decode()[:300]}")
        except OSError: pass
        time.sleep(2 + 3 * t)
    sys.exit(f"{path}: Stripe not answering")

def every(path):
    after = None
    while True:
        r = api(path + ("&" if "?" in path else "?") + "limit=100" + (f"&starting_after={after}" if after else ""))
        yield from r["data"]
        if not r["has_more"]: return
        after = r["data"][-1]["id"]

links = [l for l in every("payment_links") if l["metadata"].get("run") == A.run]
sold = {}
for l in links:
    sold[l["id"]] = sum(1 for s in every(f"checkout/sessions?payment_link={l['id']}&status=complete") if s["payment_status"] == "paid")
# units sold outside Stripe (UK + EU on eBay): one number in ebay_sold.txt beside stock.json
ebay = 0
try: ebay = int(open(os.path.join(os.path.dirname(os.path.abspath(A.out)), "ebay_sold.txt")).read())
except FileNotFoundError: pass
total = sum(sold.values()) + ebay; left = max(0, A.cap - total)
print(f"run {A.run}: {total} sold of {A.cap}, {left} left, {len(links)} links")
for l in links:
    if left == 0:
        if l["active"]:
            print("  off", l["metadata"].get("kit"), l["metadata"].get("region"))
            if not A.dry: api(f"payment_links/{l['id']}", {"active": "false"})
    elif l["active"]:
        want = sold[l["id"]] + left
        have = ((l.get("restrictions") or {}).get("completed_sessions") or {}).get("limit")
        if have != want and not A.dry: api(f"payment_links/{l['id']}", {"restrictions[completed_sessions][limit]": want})
stock = {"run": A.run, "cap": A.cap, "sold": total, "left": left, "open": left > 0 and any(l["active"] for l in links)}
old = None
try: old = {k: v for k, v in json.load(open(A.out)).items() if k != "updated"}
except (OSError, ValueError): pass
if old != stock:
    stock["updated"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if not A.dry: json.dump(stock, open(A.out, "w"), indent=1)
    print("stock.json changed:", stock)
else: print("stock.json unchanged")
