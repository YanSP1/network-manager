"""Local inventory simulator. No requests to the listed devices."""
import os
import sqlite3
from contextlib import closing
from ipaddress import ip_address, ip_network
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
DB = os.getenv("INVENTORY_DB", "inventory.sqlite3")
app = FastAPI(title="Network Manager", version="1.0")
POOL = ip_network("192.0.2.0/24")
with closing(sqlite3.connect(DB)) as db, db:
    db.executescript("""
    CREATE TABLE IF NOT EXISTS devices(
      id INTEGER PRIMARY KEY, name TEXT NOT NULL, ip TEXT UNIQUE, online INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS events(
      id INTEGER PRIMARY KEY, device INTEGER REFERENCES devices(id),
      online INTEGER, at TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    if not db.execute("SELECT 1 FROM devices").fetchone():
        db.executemany("INSERT INTO devices(name,ip,online) VALUES(?,?,?)", [
            ("Core RJ", "192.0.2.1", 1), ("Switch LAB", "192.0.2.2", 1),
            ("ONT Demo", "192.0.2.3", 0)])


class Device(BaseModel):
    name: str = Field(min_length=1, max_length=48)
    ip: str


@app.get("/")
def home():
    return FileResponse(ROOT / "network.html")


@app.get("/api/inventory")
def inventory():
    with closing(sqlite3.connect(DB)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        devices = db.execute("SELECT * FROM devices ORDER BY id")
        events = db.execute("""SELECT name,e.online,e.at FROM events e
            JOIN devices d ON d.id=e.device ORDER BY e.id DESC LIMIT 20""")
        return dict(devices=list(map(dict, devices)), events=list(map(dict, events)))


@app.post("/api/devices", status_code=201)
def register(item: Device):
    name = item.name.strip()
    try:
        address = ip_address(item.ip)
        if not name or address not in POOL or address in (POOL[0], POOL[-1]):
            raise ValueError
    except ValueError:
        raise HTTPException(422, "Use um nome e um IP entre 192.0.2.1 e 192.0.2.254.")
    try:
        with closing(sqlite3.connect(DB)) as db, db:
            key = db.execute("INSERT INTO devices(name,ip,online) VALUES(?,?,1)",
                             (name, str(address))).lastrowid
            db.execute("INSERT INTO events(device,online) VALUES(?,1)", (key,))
            return {"id": key}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "IP já cadastrado.")


@app.post("/api/devices/{key}/toggle")
def toggle(key: int):
    with closing(sqlite3.connect(DB)) as db, db:
        if not db.execute("UPDATE devices SET online=1-online WHERE id=?", (key,)).rowcount:
            raise HTTPException(404, "Dispositivo inexistente.")
        db.execute("INSERT INTO events(device,online) SELECT id,online FROM devices WHERE id=?", (key,))
        return {"id": key}
