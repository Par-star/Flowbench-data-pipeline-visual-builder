"""
Node runner implementations. Every runner is intentionally small and
self-contained so new step types can be added without touching the
scheduler in executor.py.

Extract runners:  (config) -> DataFrame
Transform/Load runners: (list_of_upstream_DataFrames, config) -> DataFrame
"""
import io
import random

import pandas as pd
import requests


# ---------------------------------------------------------------- extract --

def extract_csv(cfg: dict) -> pd.DataFrame:
    path = cfg.get("source", "")
    if path.startswith("http://") or path.startswith("https://"):
        resp = requests.get(path, timeout=15)
        resp.raise_for_status()
        return pd.read_csv(io.StringIO(resp.text))
    return pd.read_csv(path)


def extract_api(cfg: dict) -> pd.DataFrame:
    url = cfg.get("source")
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    payload = resp.json()
    if isinstance(payload, dict):
        # try common envelope keys, else wrap as a single row
        for key in ("data", "results", "items"):
            if key in payload and isinstance(payload[key], list):
                return pd.DataFrame(payload[key])
        return pd.DataFrame([payload])
    return pd.DataFrame(payload)


def extract_database(cfg: dict) -> pd.DataFrame:
    from sqlalchemy import create_engine
    conn_str = cfg.get("source")
    query = cfg.get("query", "SELECT 1")
    engine = create_engine(conn_str)
    return pd.read_sql(query, engine)


def extract_demo(cfg: dict) -> pd.DataFrame:
    """Fallback used when no real source is configured yet, so the
    canvas is runnable immediately after dragging a node in."""
    n = int(cfg.get("batchSize", 500))
    return pd.DataFrame({
        "id": range(1, n + 1),
        "value": [round(random.uniform(0, 1000), 2) for _ in range(n)],
        "category": [random.choice(["a", "b", "c"]) for _ in range(n)],
    })


EXTRACT_RUNNERS = {
    "CSV File": extract_csv,
    "REST API": extract_api,
    "Database": extract_database,
    "default": extract_demo,
}


# -------------------------------------------------------------- transform --

def _concat(upstream: list[pd.DataFrame]) -> pd.DataFrame:
    if not upstream:
        return pd.DataFrame()
    if len(upstream) == 1:
        return upstream[0]
    return pd.concat(upstream, ignore_index=True, sort=False)


def transform_filter(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    df = _concat(upstream)
    expr = cfg.get("expression")
    if expr:
        try:
            return df.query(expr)
        except Exception:
            pass  # fall through to unfiltered df rather than crash the run
    return df


def transform_map(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    df = _concat(upstream).copy()
    # expects config like {"rename": "old:new,old2:new2"}
    rename_spec = cfg.get("expression", "")
    mapping = {}
    for pair in rename_spec.split(","):
        if ":" in pair:
            old, new = pair.split(":", 1)
            mapping[old.strip()] = new.strip()
    if mapping:
        df = df.rename(columns=mapping)
    return df


def transform_aggregate(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    df = _concat(upstream)
    group_col = cfg.get("expression") or (df.columns[0] if len(df.columns) else None)
    if group_col and group_col in df.columns:
        numeric_cols = df.select_dtypes("number").columns
        return df.groupby(group_col)[list(numeric_cols)].sum().reset_index()
    return df


def transform_join(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    if len(upstream) < 2:
        return _concat(upstream)
    left, right = upstream[0], upstream[1]
    on = cfg.get("expression") or None
    common = [c for c in left.columns if c in right.columns]
    key = on or (common[0] if common else None)
    if key:
        return left.merge(right, on=key, how="inner", suffixes=("", "_r"))
    return pd.concat([left, right], axis=1)


TRANSFORM_RUNNERS = {
    "Filter Rows": transform_filter,
    "Map Fields": transform_map,
    "Aggregate": transform_aggregate,
    "Join": transform_join,
    "default": lambda upstream, cfg: _concat(upstream),
}


# -------------------------------------------------------------------- load --

def load_database(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    from sqlalchemy import create_engine
    df = _concat(upstream)
    conn_str = cfg.get("target")
    table = cfg.get("table", "pipeline_output")
    if conn_str:
        engine = create_engine(conn_str)
        df.to_sql(table, engine, if_exists=cfg.get("writeMode", "append"), index=False)
    return df


def load_file(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    df = _concat(upstream)
    path = cfg.get("target", "output.csv")
    df.to_csv(path, index=False)
    return df


def load_webhook(upstream: list[pd.DataFrame], cfg: dict) -> pd.DataFrame:
    df = _concat(upstream)
    url = cfg.get("target")
    if url:
        requests.post(url, json=df.to_dict(orient="records")[:500], timeout=15)
    return df


LOAD_RUNNERS = {
    "Database": load_database,
    "File Export": load_file,
    "Webhook": load_webhook,
    "default": lambda upstream, cfg: _concat(upstream),
}
