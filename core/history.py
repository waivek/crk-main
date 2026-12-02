"""Request history: which requests are kept, whose IP each came from, and the page that lists them."""

from datetime import datetime

from core.sitemap import crumbs

PER_PAGE = 100  # requests on one page of /admin/history/


def record(now: datetime, method: str, path: str, query: str, status: int, size: int | None,
           cf_connecting_ip: str | None, remote_addr: str | None, user_agent: str,
           duration_ms: float | None = None) -> dict | None:
    """The row to save for one request, or None for one not worth keeping (static files, health checks).
    Behind the Cloudflare tunnel the socket's peer is cloudflared, so the visitor is CF-Connecting-IP.
    `size` is the response body in bytes, None when it isn't known up front (a streamed response).
    `duration_ms` is how long the app took to make the response: from the first before_request hook
    to after_request, so not gunicorn, the network, the saving of this row or a streamed body."""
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
        "duration_ms": None if duration_ms is None else round(duration_ms, 3),
    }


def page_of(requested: str | None, total: int) -> dict:
    """Which page to show (1 = newest), from ?page= as sent; anything odd or out of range is clamped.
    `offset` and `limit` are for the query."""
    last = max(1, -(-total // PER_PAGE))
    number = min(max(int(requested), 1), last) if requested and requested.isdigit() else 1
    return {"number": number, "last": last, "total": total,
            "offset": (number - 1) * PER_PAGE, "limit": PER_PAGE}


def history_view(rows: list[dict], page: dict, site: str) -> dict:
    """One page, newest first, as loaded. `at` stays ISO for the browser to show in its own time zone;
    `at_utc` is what shows without JavaScript. `n` counts from the newest request overall."""
    number, last = page["number"], page["last"]
    return {
        "crumbs": crumbs(site, "/admin/history/"),
        "requests": [
            {**row,
             "n": page["offset"] + i + 1,
             "at_utc": datetime.fromisoformat(row["at"]).strftime("%Y-%m-%d %H:%M:%S UTC"),
             "size_label": size_label(row["size"]),
             "duration_label": duration_label(row.get("duration_ms")),
             "status_kind": status_kind(row["status"])}
            for i, row in enumerate(rows)
        ],
        "total": page["total"], "page": number, "last": last,
        "first_n": page["offset"] + 1 if rows else 0, "last_n": page["offset"] + len(rows),
        "newer": number - 1 if number > 1 else None,
        "older": number + 1 if number < last else None,
        "pages": page_numbers(number, last),
    }


def page_numbers(number: int, last: int) -> list[int | None]:
    """The pager's numbers: the first, the last, and the current one with its neighbours; None is a
    gap ("…"). A gap of a single page shows that page instead: 1 2 3 [4] 5 … 9, never 1 … 3."""
    shown = sorted({1, last, *range(max(1, number - 1), min(last, number + 1) + 1)})
    out: list[int | None] = []
    for n in shown:
        if out and n - out[-1] == 2:
            out.append(n - 1)
        elif out and n - out[-1] > 2:
            out.append(None)
        out.append(n)
    return out


def count_label(total: int) -> str:
    """The history's card on /admin/: 1 request, 1,204 requests."""
    return f"{total:,} request" + ("" if total == 1 else "s")


def size_label(size: int | None) -> str:
    if size is None:
        return "—"
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / 1024 / 1024:.1f} MB"


def duration_label(ms: float | None) -> str:
    """0.42 ms, 12.3 ms, 128 ms, 1.24 s; — for rows saved before durations were."""
    if ms is None:
        return "—"
    if ms < 9.995:
        return f"{ms:.2f} ms"
    if ms < 99.95:
        return f"{ms:.1f} ms"
    if ms < 999.5:
        return f"{ms:.0f} ms"
    return f"{ms / 1000:.2f} s"


def status_kind(status: int) -> str:
    return {3: "redirect", 4: "client-error", 5: "server-error"}.get(status // 100, "")
