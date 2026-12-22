def simulate(rows, rules, margin, leverage, stop, trail, fee, side):
    trades=[]; pos=None; equity=0
    sign=1 if side=="LONG" else -1
    for i in range(1,len(rows)):
        t,p=rows[i]
        if pos:
            entry,opened,best=pos
            best=max(best,p) if sign==1 else min(best,p)
            pnl=margin*leverage*sign*(p/entry-1)-margin*leverage*fee*(1+p/entry)
            reversal=sign*(best-p)/best*100
            if pnl<=-stop or reversal>=trail:
                trades.append(dict(entry_time=opened,exit_time=t,entry=entry,exit=p,pnl=pnl)); equity+=pnl; pos=None
            else: pos=(entry,opened,best)
        elif all(rule(rows,i) for rule in rules):
            pos=(p,t,p)
    return trades,pos,equity
