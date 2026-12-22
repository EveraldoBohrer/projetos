import argparse
from market import ranked_symbols,candles
from engine import simulate
from storage import save_run

def run(limit=20,interval="5m",lookback=24,drop=5,margin=1,leverage=20,stop=3,trail=5,fee=.0005):
    results=[]
    for ticker in ranked_symbols(limit):
        symbol=ticker["symbol"]
        try:
            rows=[(r[0],float(r[4])) for r in candles(symbol,interval,1500)]
            def signal(rows,i):
                if i<lookback:return False
                peak=max(p for _,p in rows[i-lookback:i])
                return (1-rows[i][1]/peak)*100>=drop
            trades,pos,pnl=simulate(rows,[signal],margin,leverage,stop,trail,fee,"SHORT")
            results.append(dict(symbol=symbol,pnl=pnl,trades=trades,open_position=pos))
        except Exception as exc:
            results.append(dict(symbol=symbol,error=str(exc)))
    config=dict(limit=limit,interval=interval,lookback=lookback,drop=drop,margin=margin,leverage=leverage,stop=stop,trail=trail,fee=fee)
    save_run(config,results)
    return results

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Simulação histórica em lote; seleção pelo ranking atual, não histórico.")
    parser.add_argument("--limit",type=int,default=20)
    parser.add_argument("--interval",default="5m")
    parser.add_argument("--lookback",type=int,default=24)
    parser.add_argument("--drop",type=float,default=5)
    args=parser.parse_args()
    for row in run(**vars(args)):
        print(row["symbol"],row.get("pnl",row.get("error")))
