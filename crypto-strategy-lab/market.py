import requests
import time
BASE="https://fapi.binance.com"
def get(path,params=None):
    r=requests.get(BASE+path,params=params,timeout=20)
    r.raise_for_status()
    return r.json()
def ranked_symbols(limit=20):
    eligible={s["symbol"] for s in get("/fapi/v1/exchangeInfo")["symbols"] if s["status"]=="TRADING" and s["contractType"]=="PERPETUAL" and s["quoteAsset"]=="USDT"}
    rows=[r for r in get("/fapi/v1/ticker/24hr") if r["symbol"] in eligible]
    return sorted(rows,key=lambda r:float(r["priceChangePercent"]),reverse=True)[:limit]
def candles(symbol,interval,limit=500):
    return [r for r in get("/fapi/v1/klines",dict(symbol=symbol,interval=interval,limit=limit)) if r[6]<time.time()*1000]
