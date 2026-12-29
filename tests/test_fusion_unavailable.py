from backend.agents.tools.utility_tools import AgreementTool, FusionTool


def test_fusion_does_not_claim_success_without_fusion_weights():
    result = FusionTool().execute({"optical_ref": "optical", "sar_ref": "sar"})

    assert result.status == "error"
    assert result.result is None
    assert "no trained fusion weights" in result.explanation


def test_agreement_does_not_claim_high_without_computed_evidence():
    result = AgreementTool().execute({"fusion_id": "unverified"})

    assert result.status == "error"
    assert result.result is None
    assert "no real fusion evidence" in result.explanation
