# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */

"""Tiny async key/value store (aiosqlite) used by the zyex-parity cogs:
lastfm, feedback, staff, autopost, roleplay, liveleaderboard. Values are JSON."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import aiosqlite

DB_PATH = Path("db") / "hx_store.db"


async def _connect() -> aiosqlite.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = await aiosqlite.connect(DB_PATH)
    await db.execute("CREATE TABLE IF NOT EXISTS kv(ns TEXT NOT NULL, k TEXT NOT NULL, v TEXT NOT NULL, PRIMARY KEY(ns, k))")
    return db


async def get(ns: str, key: str, default: Any = None) -> Any:
    async with await _connect() as db:
        cur = await db.execute("SELECT v FROM kv WHERE ns=? AND k=?", (ns, str(key)))
        row = await cur.fetchone()
    return json.loads(row[0]) if row else default


async def put(ns: str, key: str, value: Any) -> None:
    async with await _connect() as db:
        await db.execute("INSERT OR REPLACE INTO kv(ns,k,v) VALUES(?,?,?)", (ns, str(key), json.dumps(value)))
        await db.commit()


async def delete(ns: str, key: str) -> None:
    async with await _connect() as db:
        await db.execute("DELETE FROM kv WHERE ns=? AND k=?", (ns, str(key)))
        await db.commit()


async def items(ns: str, prefix: str = "") -> list[tuple[str, Any]]:
    async with await _connect() as db:
        cur = await db.execute("SELECT k, v FROM kv WHERE ns=? AND k LIKE ?", (ns, prefix + "%"))
        rows = await cur.fetchall()
    return [(k, json.loads(v)) for k, v in rows]

# /**
#  * Project: zyex
#  * Author: holdsworld (v e x o)
#  * Organization: FerenX Development
#  * GitHub: https://github.com/sliceisop-j4l6
#  * License: Custom
#  *
#  * © 2026 FerenX Development. All rights reserved.
#  */
