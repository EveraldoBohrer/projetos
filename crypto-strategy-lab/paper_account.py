import sqlite3
from pathlib import Path
class PaperAccount:
    def __init__(self,path=None,initial=100):
        self.db=sqlite3.connect(path or Path(__file__).with_name("paper.db"))
        self.db.execute("CREATE TABLE IF NOT EXISTS account (id INTEGER PRIMARY KEY CHECK(id=1), balance REAL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS positions (symbol TEXT PRIMARY KEY, entry REAL, best REAL, margin REAL, leverage REAL)")
        self.db.execute("INSERT OR IGNORE INTO account VALUES (1,?)",(initial,))
        self.db.commit()
    def available(self):
        return self.db.execute("SELECT balance-(SELECT COALESCE(SUM(margin),0) FROM positions) FROM account").fetchone()[0]
    def open(self,symbol,price,margin,leverage):
        if min(price,margin,leverage)<=0: raise ValueError("Invalid position")
        with self.db:
            self.db.execute("UPDATE account SET balance=balance WHERE id=1")
            if self.available()<margin:return False
            return self.db.execute("INSERT OR IGNORE INTO positions VALUES (?,?,?,?,?)",(symbol,price,price,margin,leverage)).rowcount==1
    def positions(self):
        return self.db.execute("SELECT * FROM positions").fetchall()
    def close(self,symbol,price,fee=.0005):
        with self.db:
            self.db.execute("UPDATE account SET balance=balance WHERE id=1")
            row=self.db.execute("SELECT entry,margin,leverage FROM positions WHERE symbol=?",(symbol,)).fetchone()
            if not row:return None
            entry,margin,lev=row
            pnl=margin*lev*(1-price/entry-fee*(1+price/entry))
            self.db.execute("UPDATE account SET balance=balance+? WHERE id=1",(pnl,))
            self.db.execute("DELETE FROM positions WHERE symbol=?",(symbol,))
            return pnl
