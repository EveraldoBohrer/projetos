import streamlit as st
import pandas as pd
from batch import run
st.title("Simulação em lote")
st.warning("Ranking atual aplicado a dados históricos; não representa seleção histórica. Sem liquidação, funding ou slippage.")
with st.form("batch"):
    limit=st.number_input("Quantidade de pares",1,100,20)
    interval=st.selectbox("Período",["1m","5m","15m","1h","4h","1d"],index=1)
    lookback=st.number_input("Janela de máxima em candles",1,500,24)
    drop=st.number_input("Queda desde máxima (%)",0.01,99.0,5.0)
    margin=st.number_input("Margem USDT",0.01,value=1.0)
    leverage=st.number_input("Alavancagem",1,125,20)
    stop=st.number_input("Stop USDT",0.01,value=3.0)
    trail=st.number_input("Trailing (%)",0.01,value=5.0)
    fee=st.number_input("Taxa por lado (%)",0.0,value=0.05)/100
    submitted=st.form_submit_button("Simular")
if submitted:
    try:
        with st.spinner("Consultando mercado e simulando"):
            rows=run(limit,interval,lookback,drop,margin,leverage,stop,trail,fee)
        st.metric("Resultado realizado USDT",round(sum(r.get("pnl",0) for r in rows),4))
        st.dataframe(pd.DataFrame([dict(par=r["symbol"],resultado=r.get("pnl"),operacoes=len(r.get("trades",[])),erro=r.get("error")) for r in rows]))
        for r in rows:
            with st.expander(r["symbol"]):
                st.dataframe(pd.DataFrame(r.get("trades",[])))
    except Exception as e:
        st.error(str(e))
