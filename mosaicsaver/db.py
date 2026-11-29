# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Base SQLite des images indexées."""
import sqlite3
from pathlib import Path

import numpy as np

SCHEMA = """
CREATE TABLE IF NOT EXISTS images(
    id INTEGER PRIMARY KEY,
    path TEXT UNIQUE NOT NULL,
    mtime REAL, size INTEGER,
    width INTEGER, height INTEGER,
    r REAL, g REAL, b REAL,
    thumb TEXT NOT NULL,
    detail REAL
);
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
"""


class DB:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(str(path))
        self.con.executescript(SCHEMA)
        cols = {r[1] for r in self.con.execute("PRAGMA table_info(images)")}
        if "detail" not in cols:   # base créée par une version antérieure
            self.con.execute("ALTER TABLE images ADD COLUMN detail REAL")
            self.con.commit()

    def get_meta(self, key, default=None):
        row = self.con.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    def set_meta(self, key, value):
        self.con.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (key, str(value)))
        self.con.commit()

    def file_states(self):
        return {p: (m, s, t) for p, m, s, t in
                self.con.execute("SELECT path, mtime, size, thumb FROM images")}

    def upsert_many(self, rows):
        self.con.executemany(
            "INSERT INTO images(path,mtime,size,width,height,r,g,b,thumb,detail) "
            "VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(path) DO UPDATE SET "
            "mtime=excluded.mtime,size=excluded.size,width=excluded.width,"
            "height=excluded.height,r=excluded.r,g=excluded.g,b=excluded.b,"
            "thumb=excluded.thumb,detail=excluded.detail", rows)
        self.con.commit()

    def missing_detail(self):
        return self.con.execute("SELECT path, thumb FROM images WHERE detail IS NULL").fetchall()

    def set_details(self, rows):
        """rows : [(detail, path), ...]"""
        self.con.executemany("UPDATE images SET detail=? WHERE path=?", rows)
        self.con.commit()

    def delete_paths(self, paths):
        self.con.executemany("DELETE FROM images WHERE path=?", [(p,) for p in paths])
        self.con.commit()

    def load_all(self):
        """-> (paths, thumbs, rgb ndarray (N,3), detail ndarray (N,) avec NaN si inconnu)"""
        rows = self.con.execute(
            "SELECT path, thumb, r, g, b, detail FROM images ORDER BY id").fetchall()
        paths = [r[0] for r in rows]
        thumbs = [r[1] for r in rows]
        rgb = np.array([r[2:5] for r in rows], dtype=np.float64).reshape(-1, 3)
        detail = np.array([np.nan if r[5] is None else r[5] for r in rows], dtype=np.float64)
        return paths, thumbs, rgb, detail
