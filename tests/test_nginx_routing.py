import re
from pathlib import Path


def test_nginx_api_route_patterns_do_not_capture_current_spa_routes():
    config = (Path(__file__).resolve().parents[1] / "nginx" / "nginx.conf").read_text(encoding="utf-8")
    endpoint_rule = "location ~ ^/(health|models|ingest|route|run)(/|$)"
    jobs_rule = "location ~ ^/(jobs|api)(/|$)"
    assert endpoint_rule in config
    assert jobs_rule in config
    api_endpoints = re.compile(r"^/(health|models|ingest|route|run)(/|$)")
    jobs_api = re.compile(r"^/(jobs|api)(/|$)")

    for path in ("/", "/console", "/about", "/explore"):
        assert api_endpoints.match(path) is None
        assert jobs_api.match(path) is None

    assert api_endpoints.match("/models")
    assert jobs_api.match("/jobs/123")
