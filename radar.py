"""New-token radar: watch DEX Screener's latest token profiles and alert on ones
that pass simple liquidity / volume / age filters. Monitoring tool, not a trading signal.
Not financial advice. See README.md for setup and tuning."""
import json
import os
import time
import urllib.request

API = "https://api.dexscreener.com"
CHAINS = set(os.getenv("CHAINS", "solana,base").split(","))
MIN_LIQ_USD = float(os.getenv("MIN_LIQ_USD", "20000"))
MIN_VOL_H24 = float(os.getenv("MIN_VOL_H24", "50000"))
MAX_AGE_HOURS = float(os.getenv("MAX_AGE_HOURS", "72"))
INTERVAL_SEC = int(os.getenv("INTERVAL_SEC", "120"))

seen = set()


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "radar-demo/0.1"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def latest_tokens():
    by_chain = {}
    for p in get("/token-profiles/latest/v1"):
        if p.get("chainId") in CHAINS:
            by_chain.setdefault(p["chainId"], []).append(p["tokenAddress"])
    return by_chain


def liq(pair):
    return (pair.get("liquidity") or {}).get("usd") or 0


def best_pairs(chain, addrs):
    """Return the most liquid pair per token (up to 30 addresses per request)."""
    best = {}
    for i in range(0, len(addrs), 30):
        for pair in get(f"/tokens/v1/{chain}/{','.join(addrs[i:i + 30])}") or []:
            addr = pair["baseToken"]["address"]
            if addr not in best or liq(pair) > liq(best[addr]):
                best[addr] = pair
    return best.values()


def age_hours(pair):
    created = pair.get("pairCreatedAt")
    return (time.time() * 1000 - created) / 3.6e6 if created else None


def passes(pair):
    vol = (pair.get("volume") or {}).get("h24") or 0
    age = age_hours(pair)
    return liq(pair) >= MIN_LIQ_USD and vol >= MIN_VOL_H24 and age is not None and age <= MAX_AGE_HOURS


def fmt(pair):
    base = pair["baseToken"]
    change = (pair.get("priceChange") or {}).get("h24")
    return (f"[{pair['chainId']}] {base.get('symbol')} | liq ${liq(pair):,.0f} | "
            f"vol24h ${(pair.get('volume') or {}).get('h24', 0):,.0f} | "
            f"24h {change}% | age {age_hours(pair):.1f}h\n{pair.get('url')}")


def notify(text):
    token, chat = os.getenv("TG_BOT_TOKEN"), os.getenv("TG_CHAT_ID")
    if not (token and chat):
        print(text, flush=True)
        return
    body = json.dumps({"chat_id": chat, "text": text, "disable_web_page_preview": True}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                 data=body, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=15)


def main():
    while True:
        try:
            for chain, addrs in latest_tokens().items():
                for pair in best_pairs(chain, addrs):
                    key = (chain, pair["baseToken"]["address"])
                    if key not in seen and passes(pair):
                        seen.add(key)
                        notify(fmt(pair))
        except Exception as e:  # keep running through API hiccups
            print("error:", e, flush=True)
        time.sleep(INTERVAL_SEC)


if __name__ == "__main__":
    main()
