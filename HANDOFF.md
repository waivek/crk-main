# crk-main: session handoff

Setting up and running it is in `CHECKLIST.md`; the todo tool has its own
`tools/todo/HANDOFF.md`. This file is only the site-wide state, gotchas and open items. Keep it
current: a commit that changes the state below updates it in the same commit.
`~/site-template/HANDOFF.md` is the overview of all the sites.

## Next session: the design of `/`, `/admin/` and `/admin/history/`

Made 2026-12-02 (sitemaps and the paged history); nobody has looked at them in a browser yet, the
pager's arrows included. Markup: `templates/request-history-base.html`, `-sitemap.html`, `request-history.html`; styles: `static/request-history/history.css` (a copy of the template's `app.css`). The same pages exist on the other sites: change the template's
CSS first and copy it (see `~/site-template/HANDOFF.md` "Next session"). `/admin/` is public.

## State (2026-12-02)

- Served at https://crk.stardews.com, route `unix:/home/vivek/crk-main/logs/gunicorn.sock` (since
  2026-12-01; port 5183 is closed). `gunicorn.conf.py` is the template's; run by systemd as
  `gunicorn@crk-main` since 2026-12-02 (`CHECKLIST.md` "Run gunicorn"): starts at boot, restarts after a crash.
- `/` and `/admin/` are sitemaps of the routes and `/admin/history/` lists every request, 100 a
  page (2026-12-02; `/` was `"Hello, World!"`). The same feature as the template's and set up like
  ui's: `request_history.py` (registered in `app.py`), `core/history.py` + `core/sitemap.py`
  (copies of the template's), `templates/request-history*.html`, `static/request-history/`, table
  `requests` in `data/crk-main-history.db`. Public, like on the other sites (`/analytics` stays
  admin-only); both recorders run.
- `app.py` was renamed from `crk-main-api.py` on 2026-12-02.
- `analytics/` records every request (admin-only `/analytics`, data in `data/analytics.sqlite3`).

## Uncommitted work, only on this disk

- `analytics/` is **untracked**: the live analytics code has never been in git. `app.py`
  (its `Analytics(app, …)` line) and most of `tools/todo/` are modified, with new
  `users_view.py`, `users.html` and `test_users_view.py`. Ask before committing any of it, and
  don't edit `app.py` until it's committed.
- `data/analytics.sqlite3` (22 MB) has no backup.

## Planned (agreed in outline in `~/site-template/HANDOFF.md`, not built)

- `/` becomes the request history from the shared package in `~/site-template` (one SQLite file
  shared with ui and pages, filtered by host). Open: admin-only via `is_admin_session` (it shows
  IPs and user agents)? Keep `analytics/` beside it? (Claude's view: yes and yes.)

## Open items

- Against the template's PHILOSOPHY (offered, not taken): no clock injection (`tools/todo/shell/web.py`
  `_now()`, `analytics/flask_ext.py`), core reads `config.RESET_TZ` / `DAILY_RESET` as globals, no
  purity test.
- Analytics and auth (`tools/todo/shell/auth.py` + `core/auth_rules.py`) are meant to move into the
  template later, with the same core/shell split.
- `README.md` is empty.
