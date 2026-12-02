"""The site's pages, from its own routes: the sitemap on / and /admin/, and the breadcrumb (with a
menu of the pages under each step) at the top of every page."""


def links(routes: list[tuple[str, frozenset[str], bool]]) -> list[str]:
    """routes: (rule, methods, takes_arguments) for every route of the app. The pages a browser can
    open: a plain GET (no arguments in the URL), but not /, static files, the health check or JSON APIs."""
    return sorted({
        rule for rule, methods, takes_arguments in routes
        if "GET" in methods and not takes_arguments and rule != "/"
        and not rule.startswith("/static/") and rule != "/healthz" and "/api/" not in rule
    })


def sitemap(routes: list[tuple[str, frozenset[str], bool]], site: str, under: str = "/") -> dict:
    """The pages under `under` (not itself) as a tree: each page under the nearest listed page above
    it (or `under`), labelled with what its path adds to that one."""
    every = links(routes)
    shown = [link for link in every if link.startswith(under) and link != under]
    pages = []
    for link in shown:
        above = [p for p in shown if p != link and p.endswith("/") and link.startswith(p)]
        parent = max(above, key=len, default=under)
        pages.append({"href": link, "label": link[len(parent):], "depth": len(above)})
    return {"crumbs": crumbs(site, under, every), "pages": pages}


# Material Symbols for the breadcrumb and its menus; any other page gets "description".
ICONS = {"/": "home", "/admin/": "shield_person", "/admin/history/": "history"}


def icon(href: str) -> str:
    return ICONS.get(href, "description")


def crumbs(site: str, path: str, every: list[str]) -> list[dict]:
    """The page's header, `site / admin / history`: every step but the last links to its folder, and
    each has a `menu` of the pages directly under it, the one on the way to `path` marked `current`."""
    parts = [p for p in path.split("/") if p]
    folders = ["/"] + ["/" + "/".join(parts[:i + 1]) + "/" for i in range(len(parts))]
    steps = [{"label": label, "href": folder, "icon": icon(folder), "menu": under(folder, every, path)}
             for label, folder in zip([site, *parts], folders)]
    return [*steps[:-1], {**steps[-1], "href": None}]


def under(folder: str, every: list[str], path: str) -> list[dict]:
    """The pages directly under `folder`: no other listed folder page between them and it."""
    inside = [p for p in every if p.startswith(folder) and p != folder]
    direct = [p for p in inside if not any(q != p and q.endswith("/") and p.startswith(q) for q in inside)]
    return [{"href": p, "label": p[len(folder):], "icon": icon(p), "current": path.startswith(p)} for p in direct]


# /admin/'s cards: the drawing each page gets, templates/cards/<name>.svg; any other page gets "page".
ART = {"/admin/history/": "history"}


def cards(view: dict, extra: dict[str, dict]) -> dict:
    """/admin/ shows its pages as cards: a drawing, the page's name, and what `extra` adds (by href:
    `meta`, a line under the name, and `figure`, a number the drawing shows)."""
    return {**view, "pages": [
        {**p, "title": p["label"].strip("/"), "art": ART.get(p["href"], "page"), "meta": "", "figure": "",
         **extra.get(p["href"], {})}
        for p in view["pages"]]}
