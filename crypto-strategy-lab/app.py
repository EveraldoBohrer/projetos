import streamlit as st
import pandas as pd
import requests
from engine import simulate
st.set_page_config(page_title="Crypto Strategy Lab",layout="wide")
st.title("Crypto Strategy Lab — simulação")
st.caption("Sem ordens reais. Backtest por fechamento de candle; não modela liquidação, funding ou slippage.")
symbol=st.text_input("Par USDT", "BTCUSDT").upper().strip()
interval=st.selectbox("Período gráfico",["1m","5m","15m","1h","4h","1d"],index=3)
limit=st.slider("Quantidade de candles",100,1500,500)
side=st.selectbox("Direção",["SHORT","LONG"])
margin=st.number_input("Margem USDT",min_value=0.01,value=1.0)
lev=st.number_input("Alavancagem",min_value=1,max_value=125,value=20)
stop=st.number_input("Stop em USDT",min_value=0.01,value=3.0)
trail=st.number_input("Reversão desde extremo (%)",min_value=0.01,value=5.0)
fee=st.number_input("Taxa por lado (%)",min_value=0.0,value=0.05)/100
n=st.number_input("Número de condições (E)",1,5,2)
rules=[]
for j in range(n):
    kind=st.selectbox("Indicador",["Variação %","Queda desde máxima %","Alta desde mínima %","Distância da média %"],key=f"k{j}")
    look=st.number_input("Janela em candles",1,200,20,key=f"l{j}")
    op=st.selectbox("Comparação",[">=","<="],key=f"o{j}")
    threshold=st.number_input("Limite %",value=5.0,key=f"t{j}")
    def rule(rows,i,k=kind,l=look,o=op,v=threshold):
        if i<l:return False
        p=rows[i][1]; prev=[x[1] for x in rows[i-l:i]]
        if k=="Variação %": x=(p/prev[0]-1)*100
        elif k=="Queda desde máxima %": x=(1-p/max(prev))*100
        elif k=="Alta desde mínima %": x=(p/min(prev)-1)*100
        else:x=(p/(sum(prev)/len(prev))-1)*100
        return x>=v if o==">=" else x<=v
    rules.append(rule)
if st.button("Executar backtest"):
    try:
        r=requests.get("https://fapi.binance.com/fapi/v1/klines",params=dict(symbol=symbol,interval=interval,limit=limit),timeout=20)
        r.raise_for_status()
        import time
        rows=[(pd.to_datetime(x[0],unit="ms",utc=True),float(x[4])) for x in r.json() if x[6]<time.time()*1000]
        trades,pos,equity=simulate(rows,rules,margin,lev,stop,trail,fee,side)
        st.metric("Resultado realizado (USDT)",f"{equity:.4f}")
        st.metric("Operações fechadas",len(trades))
        st.line_chart(pd.DataFrame(rows,columns=["Data","Preço"]).set_index("Data"))
        st.dataframe(pd.DataFrame(trades))
        if pos:st.info("Posição virtual ainda aberta; excluída do resultado realizado.")
    except Exception as e:st.error(f"Falha ao obter dados ou simular: {e}")
