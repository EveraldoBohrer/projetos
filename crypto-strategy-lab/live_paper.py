import time
import argparse
from market import ranked_symbols,get
from storage import save_run

def monitor(limit=20,drop=5,margin=1,leverage=20,stop=3,trail=5,fee=.0005,poll=10):
    peaks={}; positions={}; universe=set(); last_refresh=0
    while True:
        try:
            if time.monotonic()-last_refresh>=300 or not universe:
                universe={r["symbol"] for r in ranked_symbols(limit)}
                last_refresh=time.monotonic()
                peaks={s:p for s,p in peaks.items() if s in universe}
            prices={r["symbol"]:float(r["price"]) for r in get("/fapi/v1/ticker/price")}
            for s in universe|positions.keys():
                if s not in prices: continue
                p=prices[s]
                if s in positions:
                    entry,best,opened=positions[s]
                    best=min(best,p)
                    pnl=margin*leverage*(1-p/entry)-margin*leverage*fee*(1+p/entry)
                    if pnl<=-stop or (p/best-1)*100>=trail:
                        save_run({"mode":"paper","symbol":s},{"entry":entry,"exit":p,"opened":opened,"closed":time.time(),"pnl":pnl})
                        del positions[s]
                        peaks[s]=p
                        print(s,"CLOSE",p,pnl,flush=True)
                    else: positions[s]=(entry,best,opened)
                else:
                    peaks[s]=max(peaks.get(s,p),p)
                    if (1-p/peaks[s])*100>=drop:
                        positions[s]=(p,p,time.time())
                        print(s,"OPEN SHORT",p,flush=True)
        except Exception as e: print("Erro de consulta:",e,flush=True)
        time.sleep(poll)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--limit",type=int,default=20)
    p.add_argument("--drop",type=float,default=5)
    p.add_argument("--margin",type=float,default=1)
    p.add_argument("--leverage",type=float,default=20)
    p.add_argument("--stop",type=float,default=3)
    p.add_argument("--trail",type=float,default=5)
    p.add_argument("--fee",type=float,default=.0005)
    p.add_argument("--poll",type=int,default=10)
    monitor(**vars(p.parse_args()))
