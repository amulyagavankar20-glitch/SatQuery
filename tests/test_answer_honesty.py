from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph

from backend.agents.final_reasoner import FinalReasoner, _synthesize_optical_lulc_answer
from backend.services.pdf_report import _to_markup


def test_ship_question_does_not_claim_nothing_was_detected():
    answer = _synthesize_optical_lulc_answer("How many ships are there?", {"fractions": {"water": 0.9, "bare": 0.1}})
    assert "cannot count" in answer
    assert "No discrete object" not in answer


def test_visual_rules_only_apply_when_an_image_is_attached(tmp_path):
    image = tmp_path / "scene.png"
    image.write_bytes(b"x")
    reasoner = FinalReasoner.__new__(FinalReasoner)
    assert "Visual observations" in reasoner.system_prompt_for([str(image)], [])
    assert "Visual observations" not in reasoner.system_prompt_for([], [])


def test_pdf_markup_converts_markdown_and_escapes_text():
    markup = _to_markup("#### Title\n* **Water:** 5 < 6 & *rising*")
    assert markup == "<b>Title</b><br/>\u2022 <b>Water:</b> 5 &lt; 6 &amp; <i>rising</i>"
    Paragraph(markup, getSampleStyleSheet()["Normal"])
