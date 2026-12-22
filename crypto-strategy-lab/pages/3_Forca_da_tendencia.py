import streamlit as st
import pandas as pd
import time
from market import get
st.title("Força da tendência")
symbol=st.sidebar.text_input("Contrato","BTCUSDT").strip().upper()
interval=st.sidebar.selectbox("Período",["1m","5m","15m","1h","4h"])
@st.fragment(run_every=10)
def monitor():
    try:
        rows=get("/fapi/v1/klines",dict(symbol=symbol,interval=interval,limit=40))
        df=pd.DataFrame([dict(t=pd.to_datetime(r[0],unit="ms",utc=True),o=float(r[1]),c=float(r[4]),v=float(r[5]),buy=float(r[9])) for r in rows])
        closed=df.iloc[:-1]
        returns=closed.c.pct_change().dropna()
        trend=returns.tail(8).mean()
        direction=1 if trend>=0 else -1
        baseline=max(returns.tail(24).abs().mean(),1e-9)
        recent=direction*returns.tail(3).mean()/baseline
        flow=(2*closed.buy.tail(3).sum()/max(closed.v.tail(3).sum(),1e-9)-1)*direction
        score=max(0,min(100,50+25*recent+25*flow))
        st.metric("Força da tendência",f"{score:.0f}/100")
        st.progress(score/100,text="Alta" if direction==1 else "Baixa")
        st.write("Enfraquecimento" if score<40 else "Progressão forte" if score>65 else "Força intermediária")
        live=df.iloc[-1]
        st.metric("Vela atual (parcial)",f"{(live.c/live.o-1)*100:+.3f}%")
        st.line_chart(df.set_index("t").c)
        st.caption("Índice heurístico baseado em retornos e fluxo agressor de velas fechadas. Vela parcial exibida separadamente. Atualização REST a cada 10 segundos; não é probabilidade de reversão.")
    except Exception as e:st.error(str(e))
with st.sidebar:
    monitor()
st.caption("Selecione o contrato e o período na barra lateral.")
