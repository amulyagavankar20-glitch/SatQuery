from pathlib import Path

import pytest

from backend.agents.graph import report_generator
from backend.agents.tools.base import ToolResult


@pytest.mark.parametrize("input_class", ["SINGLE_OPTICAL", "BI_TEMPORAL", "OPTICAL_SAR"])
def test_report_generator_passes_asset_images_to_final_reasoner(monkeypatch, input_class):
    image = str(Path("data/fixtures/synthetic_optical_demo.tif").resolve())
    captured = {}

    class Reasoner:
        def reason_sync(self, **kwargs):
            captured.update(kwargs)
            return "Evidence based response", "test"

    monkeypatch.setattr("backend.agents.final_reasoner.get_final_reasoner", lambda: Reasoner())
    state = {
        "job_id": "image-ref-regression",
        "user_query": "Describe the supplied scene",
        "input_class": input_class,
        "selected_tools": ["lulc_map"],
        "specialist_results": [ToolResult(
            tool_id="lulc_map", status="success", input_refs=[image], result={"answer": "scene analyzed"},
            explanation="test evidence",
        )],
        "assets": [{"file_path": image}],
        "status": "running",
    }

    report_generator(state)

    assert captured["image_refs"] == [image]

