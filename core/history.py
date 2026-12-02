"""Request history: which requests are kept, whose IP each came from, and the page that lists them."""

from datetime import datetime

PER_PAGE = 100  # requests on one page of /admin/history/


def record(now: datetime, method: str, path: str, query: str, status: int, size: int | None,
           cf_connecting_ip: str | None, remote_addr: str | None, user_agent: str) -> dict | None:
    """The row to save for one request, or None for one not worth keeping (static files, health checks).
    Behind the Cloudflare tunnel the socket's peer is cloudflared, so the visitor is CF-Connecting-IP.
    `size` is the response body in bytes, None when it isn't known up front (a streamed response)."""
    if path.startswith("/static/") or path == "/healthz":
        return None
    return {
        "at": now.isoformat(timespec="seconds"),
        "ip": cf_connecting_ip or remote_addr or "",
        "method": method,
        "path": f"{path}?{query}" if query else path,
        "status": status,
        "size": size,
        "user_agent": user_agent,
    }


def page_of(requested: str | None, total: int) -> dict:
    """Which page to show (1 = newest), from ?page= as sent; anything odd or out of range is clamped.
    `offset` and `limit` are for the query."""
    last = max(1, -(-total // PER_PAGE))
    number = min(max(int(requested), 1), last) if requested and requested.isdigit() else 1
    return {"number": number, "last": last, "total": total,
            "offset": (number - 1) * PER_PAGE, "limit": PER_PAGE}


def history_view(rows: list[dict], page: dict) -> dict:
    """One page, newest first, as loaded. `at` stays ISO for the browser to show in its own time zone;
    `at_utc` is what shows without JavaScript. `n` counts from the newest request overall."""
    number, last = page["number"], page["last"]
    return {
        "requests": [
            {**row,
             "n": page["offset"] + i + 1,
             "at_utc": datetime.fromisoformat(row["at"]).strftime("%Y-%m-%d %H:%M:%S UTC"),
             "size_label": size_label(row["size"]),
             "status_kind": status_kind(row["status"])}
            for i, row in enumerate(rows)
        ],
        "total": page["total"], "page": number, "last": last,
        "newer": number - 1 if number > 1 else None,
        "older": number + 1 if number < last else None,
    }


def size_label(size: int | None) -> str:
    if size is None:
        return "—"
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / 1024 / 1024:.1f} MB"


def status_kind(status: int) -> str:
    return {3: "redirect", 4: "client-error", 5: "server-error"}.get(status // 100, "")
