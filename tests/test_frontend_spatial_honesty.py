from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_frontend_hides_map_when_bounds_are_missing_or_invalid():
    geo = (ROOT / "web/src/lib/geo.ts").read_text(encoding="utf-8")
    viewport = (ROOT / "web/src/components/Viewport.tsx").read_text(encoding="utf-8")

    assert "export function sanitizeBounds(raw: unknown): BBox | null" in geo
    assert "return null" in geo
    assert "DEFAULT_WGS84_BOUNDS" not in geo
    assert "const sceneBounds = sanitizeBounds(base.bounds ?? completed?.bounds)" in viewport
    assert "Map location is unavailable because the imagery has no verified geographic bounds." in viewport


def test_frontend_omits_confidence_when_the_job_has_no_confidence():
    console = (ROOT / "web/src/state/console.tsx").read_text(encoding="utf-8")

    assert 'if (!raw) return undefined;' in console
    assert 'return "Medium";' not in console
