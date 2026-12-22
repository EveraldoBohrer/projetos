import streamlit as st
import pandas as pd
import json
from storage import connect
st.title("Resultados registrados")
with connect() as c:
    rows=c.execute("SELECT created,config,result FROM runs ORDER BY id DESC LIMIT 1000").fetchall()
data=[]
for created,config,result in rows:
    cfg=json.loads(config); res=json.loads(result)
    if cfg.get("mode")=="paper":
        data.append(dict(data=created,par=cfg["symbol"],entrada=res["entry"],saida=res["exit"],resultado=res["pnl"]))
if data:
    df=pd.DataFrame(data)
    st.metric("Resultado realizado (USDT)",round(df.resultado.sum(),4))
    st.dataframe(df)
else: st.info("Nenhuma operação virtual encerrada registrada.")
if st.button("Atualizar"): st.rerun()
