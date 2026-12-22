import sqlite3
import json
from pathlib import Path
DB=Path(__file__).with_name("simulation.db")
def connect():
    c=sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS strategies (name TEXT PRIMARY KEY, config TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, config TEXT NOT NULL, result TEXT NOT NULL)")
    return c
def save_strategy(name,config):
    with connect() as c:
        c.execute("INSERT OR REPLACE INTO strategies VALUES (?,?)",(name,json.dumps(config)))
def load_strategies():
    with connect() as c:
        return {name:json.loads(config) for name,config in c.execute("SELECT name,config FROM strategies")}
def save_run(config,result):
    with connect() as c:
        c.execute("INSERT INTO runs(config,result) VALUES (?,?)",(json.dumps(config,default=str),json.dumps(result,default=str)))
