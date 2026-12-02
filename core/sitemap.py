"""The sitemap on / and /admin/: the pages of the site a browser can open, from its own routes."""


def sitemap(routes: list[tuple[str, frozenset[str], bool]], site: str, under: str = "/") -> dict:
    """routes: (rule, methods, takes_arguments) for every route of the app. Listed: pages under
    `under` that open with a plain GET (no arguments in the URL), but not `under` itself, static
    files, the health check or JSON APIs."""
    links = sorted({
        rule for rule, methods, takes_arguments in routes
        if "GET" in methods and not takes_arguments and rule.startswith(under) and rule != under
        and not rule.startswith("/static/") and rule != "/healthz" and "/api/" not in rule
    })
    return {"heading": site if under == "/" else f"{site} {under}", "links": links}
