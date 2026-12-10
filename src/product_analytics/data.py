"""Download raw CSVs and expose them as DuckDB views (sql/00_views.sql)."""
from __future__ import annotations

import duckdb
import pandas as pd
import requests

from . import config as cfg


def download(force: bool = False) -> None:
    for name, url in cfg.FILES.items():
        p = cfg.DATA_RAW / name
        if p.exists() and not force:
            continue
        r = requests.get(url, timeout=300)
        r.raise_for_status()
        p.write_bytes(r.content)


def sql(name: str, **params) -> str:
    text = (cfg.SQL / name).read_text(encoding="utf-8")
    return text.format(raw=cfg.DATA_RAW.as_posix(), **params)


def connect(raw_dir=None) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    raw = (raw_dir or cfg.DATA_RAW).as_posix()
    con.execute((cfg.SQL / "00_views.sql").read_text(encoding="utf-8").format(raw=raw))
    return con


def query(con, name: str, **params) -> pd.DataFrame:
    text = (cfg.SQL / name).read_text(encoding="utf-8").format(**params)
    return con.execute(text).df()
