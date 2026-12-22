import os
import time
import hmac
import hashlib
from urllib.parse import urlencode
import requests

class DemoFutures:
    BASE = "https://demo-fapi.binance.com"
    def __init__(self):
        self.key=os.environ.get("BINANCE_DEMO_API_KEY")
        self.secret=os.environ.get("BINANCE_DEMO_API_SECRET")
        if not self.key or not self.secret:
            raise RuntimeError("Configure as credenciais de demonstração localmente.")
        self.session=requests.Session()
        self.session.headers["X-MBX-APIKEY"]=self.key
    def signed(self,path,params=None):
        server=self.session.get(self.BASE+"/fapi/v1/time",timeout=10)
        server.raise_for_status()
        query=urlencode({**(params or {}),"timestamp":server.json()["serverTime"],"recvWindow":5000})
        sig=hmac.new(self.secret.encode(),query.encode(),hashlib.sha256).hexdigest()
        r=self.session.get(self.BASE+path+"?"+query+"&signature="+sig,timeout=15)
        r.raise_for_status()
        return r.json()
    def account(self):
        return self.signed("/fapi/v3/account")
    def positions(self):
        return self.signed("/fapi/v3/positionRisk")
    def open_orders(self,symbol=None):
        return self.signed("/fapi/v1/openOrders",{"symbol":symbol} if symbol else {})
