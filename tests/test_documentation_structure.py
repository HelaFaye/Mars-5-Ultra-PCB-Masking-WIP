from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_HEADINGS = {
    "docs/PROGRESS_AND_HANDOFF.md": "# Progress and Handoff",
    "docs/REVIEW_AND_REFINEMENT_PLAN.md": "# Engineering Review and Refinement Plan",
    "docs/VERIFICATION_MATRIX.md": "# Verification Matrix",
}


def test_engineering_record_titles_match_their_paths():
    for relative_path, expected_heading in EXPECTED_HEADINGS.items():
        contents = (ROOT / relative_path).read_text(encoding="utf-8")
        assert contents.splitlines()[0] == expected_heading


def test_verification_matrix_separates_ci_evidence_from_qualification():
    contents = (ROOT / "docs/VERIFICATION_MATRIX.md").read_text(encoding="utf-8")
    assert "| Verification item | CI / static result | Qualification state | Remaining gate |" in contents
    assert "PHYSICAL FIT STATUS: NOT TESTABLE" in contents
    assert "18 total gaps" in contents
    assert "NOT FOR FABRICATION" in contents
