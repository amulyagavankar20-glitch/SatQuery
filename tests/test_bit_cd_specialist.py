"""Tests for bit_cd specialist tool and BIT-LEVIR ONNX change detection."""

from pathlib import Path
import pytest
import numpy as np
from backend.agents.tools.bit_cd import BITChangeDetectionTool
from backend.services.bit_service import BITService
from backend.agents.tools.base import ToolResult


def test_bit_cd_tool_instantiation():
    tool = BITChangeDetectionTool()
    assert tool.tool_id == "bit_cd"


def test_bit_service_instantiation():
    service = BITService()
    assert service is not None


def test_bit_onnx_model_availability():
    onnx_path = Path("models/BIT_LEVIR_model.onnx")
    assert onnx_path.exists(), "BIT-LEVIR ONNX model file must exist in models/"


def test_bit_inference_error_is_reported_as_tool_failure(tmp_path):
    before = tmp_path / "before.png"
    after = tmp_path / "after.png"
    before.write_bytes(b"test")
    after.write_bytes(b"test")

    class BrokenBITService:
        def run_change_detection(self, **kwargs):
            raise FileNotFoundError("BIT model unavailable for this test")

    tool = BITChangeDetectionTool()
    tool.bit_service = BrokenBITService()
    result = tool.execute({"pre_image": str(before), "post_image": str(after)})

    assert result.status == "error"
    assert result.result is None
    assert "BIT change detection unavailable" in result.explanation


def test_bit_tool_error_fails_graph_job_and_skips_vectorization(monkeypatch):
    from backend.agents.graph import after_bit_cd, bit_cd, report_generator

    image = str(Path("data/fixtures/synthetic_optical_demo.tif").resolve())
    tool_failure = ToolResult(
        tool_id="bit_cd", status="error", input_refs=[image], result=None,
        explanation="BIT change detection unavailable: model missing",
    )
    monkeypatch.setattr(
        "backend.agents.graph._execute_tool",
        lambda state, tool_id, params: {"specialist_results": [tool_failure]},
    )
    state = {
        "job_id": "bit-error-status",
        "user_query": "What changed between the images?",
        "input_class": "BI_TEMPORAL",
        "assets": [{"file_path": image}, {"file_path": image}],
        "selected_tools": ["bit_cd", "vectorize"],
        "specialist_results": [],
        "status": "running",
    }

    updates = bit_cd(state)
    state.update(updates)
    assert state["status"] == "failed"
    assert after_bit_cd(state) == "evidence_fusion"

    report = report_generator(state)
    assert report["status"] == "failed"
    assert "model missing" in report["final_answer"]
    assert "statistics" not in str(report["report"])
