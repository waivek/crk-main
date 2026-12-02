"""The sitemap on / and /admin/: the pages of the site a browser can open, from its own routes."""


def sitemap(routes: list[tuple[str, frozenset[str], bool]], site: str, under: str = "/") -> dict:
    """routes: (rule, methods, takes_arguments) for every route of the app. Listed: pages under
    `under` that open with a plain GET (no arguments in the URL), but not `under` itself, static
    files, the health check or JSON APIs. Shown as a tree: each page under the nearest listed page
    above it (or `under`), labelled with what its path adds to that one."""
    links = sorted({
        rule for rule, methods, takes_arguments in routes
        if "GET" in methods and not takes_arguments and rule.startswith(under) and rule != under
        and not rule.startswith("/static/") and rule != "/healthz" and "/api/" not in rule
    })
    pages = []
    for link in links:
        above = [p for p in links if p != link and p.endswith("/") and link.startswith(p)]
        parent = max(above, key=len, default=under)
        pages.append({"href": link, "label": link[len(parent):], "depth": len(above)})
    return {"crumbs": crumbs(site, under), "pages": pages}


def crumbs(site: str, path: str) -> list[dict]:
    """The page's header, `site / admin / history`: every step but the last links to its folder."""
    parts = [p for p in path.split("/") if p]
    steps = [{"label": site, "href": "/"}] + [
        {"label": part, "href": "/" + "/".join(parts[:i + 1]) + "/"} for i, part in enumerate(parts)]
    return [*steps[:-1], {**steps[-1], "href": None}]


# /admin/'s cards: the drawing each page gets, templates/cards/<name>.svg; any other page gets "page".
ART = {"/admin/history/": "history"}


def cards(view: dict, extra: dict[str, dict]) -> dict:
    """/admin/ shows its pages as cards: a drawing, the page's name, and what `extra` adds (by href:
    `meta`, a line under the name, and `figure`, a number the drawing shows)."""
    return {**view, "pages": [
        {**p, "title": p["label"].strip("/"), "art": ART.get(p["href"], "page"), "meta": "", "figure": "",
         **extra.get(p["href"], {})}
        for p in view["pages"]]}
