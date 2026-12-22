import streamlit as st
import pandas as pd
from market import ranked_symbols
st.set_page_config(page_title="Scanner Binance Futures")
st.title("Scanner de altas em 24 horas")
limit=st.slider("Quantidade de pares",5,100,20)
if st.button("Atualizar ranking"):
    try:
        rows=ranked_symbols(limit)
        st.dataframe(pd.DataFrame([{"Par":r["symbol"],"Alta 24h (%)":float(r["priceChangePercent"]),"Preço":float(r["lastPrice"]),"Volume USDT":float(r["quoteVolume"])} for r in rows]))
    except Exception as e:
        st.error(str(e))
