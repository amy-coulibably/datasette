"""Fonction à publier comme Domino endpoint : requêtes SQL en lecture seule sur base.db.

Fichier : sql_endpoint.py   Fonction : query
Appel   : {"data": {"sql": "select * from accounts where id = ?", "params": [42]}}
"""
import os
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(os.environ.get("SQLITE_PATH", Path(__file__).parent / "base.db")).resolve()
MAX_ROWS = int(os.environ.get("SQLITE_MAX_ROWS", "1000"))
TIMEOUT_S = float(os.environ.get("SQLITE_TIMEOUT_S", "10"))

# Seules les opérations de lecture sont autorisées
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}


def query(sql, params=None):
    """Exécute une requête SELECT et renvoie colonnes et lignes."""
    if not isinstance(sql, str) or not sql.strip():
        return {"ok": False, "error": "paramètre 'sql' manquant"}
    start = time.perf_counter()
    try:
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        try:
            con.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
            deadline = time.monotonic() + TIMEOUT_S
            con.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 10_000)
            cur = con.execute(sql, params or [])
            if cur.description is None:
                return {"ok": False, "error": "seules les requêtes de lecture (SELECT) sont acceptées"}
            columns = [d[0] for d in cur.description]
            rows = cur.fetchmany(MAX_ROWS + 1)
        finally:
            con.close()
    except (sqlite3.Error, ValueError, TypeError) as e:
        msg = str(e)
        if "not authorized" in msg or "readonly" in msg:
            msg = "opération refusée : la base est servie en lecture seule"
        elif "interrupted" in msg:
            msg = f"requête interrompue : durée maximale de {TIMEOUT_S:g} s dépassée"
        return {"ok": False, "error": msg}
    clean = lambda v: f"<blob {len(v)} octets>" if isinstance(v, bytes) else v
    return {
        "ok": True,
        "columns": columns,
        "rows": [[clean(v) for v in r] for r in rows[:MAX_ROWS]],
        "row_count": min(len(rows), MAX_ROWS),
        "truncated": len(rows) > MAX_ROWS,
        "elapsed_ms": round((time.perf_counter() - start) * 1000, 1),
    }
