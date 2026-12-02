"""Request history: every request is saved and /admin/history/ lists them, 100 a page; / and
/admin/ are sitemaps (the same feature as ~/site-template's; the rules are core/history.py and
core/sitemap.py, copies of the template's, pure and tested there).

This module is the shell: the SQLite storage in data/crk-main-history.db, the after_request
hook that saves each request, and the three routes. Registered by register_history(app)."""

import sqlite3
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, current_app, g, render_template, request

from core import history, sitemap

DB_PATH = Path(__file__).resolve().parent / "data" / "crk-main-history.db"
SITE = "crk-main"

# Append-only: entry i takes the database from `PRAGMA user_version` i to i + 1.
MIGRATIONS = [
    """
    CREATE TABLE requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        at TEXT NOT NULL,
        ip TEXT NOT NULL,
        method TEXT NOT NULL,
        path TEXT NOT NULL,
        status INTEGER NOT NULL,
        user_agent TEXT NOT NULL,
        size INTEGER
    ) STRICT
    """,
    # 2: how long the app took to answer, in milliseconds (NULL for rows saved before this)
    "ALTER TABLE requests ADD COLUMN duration_ms REAL",
]


def register_history(app: Flask, db_path: Path = DB_PATH, clock=lambda: datetime.now(timezone.utc),
                     timer=time.perf_counter) -> None:
    """`timer` (seconds, monotonic) measures how long each request took. Call this before anything
    else adds a before_request hook, so the time covers them too."""
    app.config["HISTORY_DB_PATH"] = str(db_path)
    app.extensions["history_db"] = threading.local()  # one connection per worker thread
    conn = _connect(str(db_path))
    try:
        _migrate(conn)
    finally:
        conn.close()

    @app.before_request
    def start_timer():
        g.history_started = timer()

    @app.after_request
    def record_request(response):
        started = g.get("history_started")  # missing if a before_request hook raised before ours ran
        duration_ms = None if started is None else (timer() - started) * 1000
        row = history.record(
            now=clock(), method=request.method, path=request.path,
            query=request.query_string.decode("latin-1"), status=response.status_code,
            size=response.content_length,
            cf_connecting_ip=request.headers.get("CF-Connecting-IP"), remote_addr=request.remote_addr,
            user_agent=request.headers.get("User-Agent", ""), duration_ms=duration_ms,
        )
        if row is not None:
            _db().execute("INSERT INTO requests (at, ip, method, path, status, size, user_agent, duration_ms)"
                          " VALUES (:at, :ip, :method, :path, :status, :size, :user_agent, :duration_ms)", row)
        return response

    @app.get("/")
    def index():
        return render_template("request-history-sitemap.html", site=SITE, asset_v=_asset_v(),
                               **sitemap.sitemap(_routes(), SITE))

    @app.get("/admin/")
    def admin():
        total = _db().execute("SELECT count(*) FROM requests").fetchone()[0]
        extra = {"/admin/history/": {"meta": history.count_label(total), "figure": f"{total:,}"}}
        return render_template("request-history-admin.html", site=SITE, asset_v=_asset_v(),
                               **sitemap.cards(sitemap.sitemap(_routes(), SITE, "/admin/"), extra))

    @app.get("/admin/history/")
    def admin_history():
        page = history.page_of(request.args.get("page"), _db().execute("SELECT count(*) FROM requests").fetchone()[0])
        rows = _db().execute("SELECT at, ip, method, path, status, size, user_agent, duration_ms FROM requests"
                             " ORDER BY id DESC LIMIT ? OFFSET ?", (page["limit"], page["offset"]))
        return render_template("request-history.html", site=SITE, asset_v=_asset_v(),
                               crumbs=sitemap.crumbs(SITE, request.path, sitemap.links(_routes())),
                               **history.history_view([dict(r) for r in rows], page))


def _routes() -> list[tuple[str, frozenset[str], bool]]:
    """Every route as (rule, methods, takes_arguments), for core/sitemap.py."""
    return [(r.rule, frozenset(r.methods or ()), bool(r.arguments)) for r in current_app.url_map.iter_rules()]


def _asset_v() -> int:
    """Busts Cloudflare's and browsers' caches of static/request-history/."""
    folder = Path(current_app.static_folder) / "request-history"
    return int(max(p.stat().st_mtime for p in folder.iterdir()))


def _db() -> sqlite3.Connection:
    """Kept open for the thread's life: closing the last connection to a WAL database checkpoints
    and syncs it, which cost ~3 ms a request once every request saved a row."""
    local = current_app.extensions["history_db"]
    if not hasattr(local, "conn"):
        local.conn = _connect(current_app.config["HISTORY_DB_PATH"])
    return local.conn


def _connect(path: str) -> sqlite3.Connection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")  # with WAL: no corruption, a power cut may lose the last rows
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    conn.execute("BEGIN IMMEDIATE")
    try:
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        for i, sql in enumerate(MIGRATIONS[version:], start=version + 1):
            for statement in filter(str.strip, sql.split(";")):
                conn.execute(statement)
            conn.execute(f"PRAGMA user_version = {i}")
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")
