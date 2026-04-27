from typing import Any, Dict

import pytest

from validation.validation import (
    Issue,
    ValidationEngine,
    initialize_issues,
    initialize_validation_engine,
    validate_submission,
)


def _make_valid_submission() -> Dict[str, Any]:
    return {
        "candidate_id": "cand_123",
        "score": 90,
        "completed": True,
        "tags": ["python", "backend"],
    }


def _engine() -> ValidationEngine:
    return initialize_validation_engine()


def _error_codes(result: Dict) -> list:
    return [e["code"] for e in result["errors"]]


# ---------------------------------------------------------------------------
# Issue
# ---------------------------------------------------------------------------

class TestIssue:
    def test_to_dict_contains_all_fields(self):
        issue = Issue(code="c", field="f", message="m", severity="error")
        d = issue.to_dict()
        assert d == {"code": "c", "field": "f", "message": "m", "severity": "error"}


# ---------------------------------------------------------------------------
# initialize_issues
# ---------------------------------------------------------------------------

class TestInitializeIssues:
    def test_returns_all_expected_keys(self):
        issues = initialize_issues()
        expected = {
            "candidate_id_required",
            "score_invalid",
            "completed_invalid",
            "tags_invalid",
            "tags_item_invalid",
            "tags_too_many",
        }
        assert set(issues.keys()) == expected

    def test_all_values_are_issue_instances(self):
        for issue in initialize_issues().values():
            assert isinstance(issue, Issue)


# ---------------------------------------------------------------------------
# ValidationEngine
# ---------------------------------------------------------------------------

class TestValidationEngine:
    def test_add_rule_appends(self):
        engine = _engine()
        before = len(engine.rules)
        engine.add_rule(lambda _: None)
        assert len(engine.rules) == before + 1

    def test_added_rule_is_enabled_by_default(self):
        engine = _engine()
        engine.add_rule(lambda _: None)
        assert engine.rules[-1].enabled is True

    def test_toggle_rule_disables_enabled_rule(self):
        engine = _engine()
        assert engine.rules[0].enabled is True
        engine.toggle_rule(0)
        assert engine.rules[0].enabled is False

    def test_toggle_rule_re_enables_disabled_rule(self):
        engine = _engine()
        engine.toggle_rule(0)
        engine.toggle_rule(0)
        assert engine.rules[0].enabled is True

    def test_toggle_rule_out_of_bounds_is_noop(self):
        engine = _engine()
        states_before = [r.enabled for r in engine.rules]
        engine.toggle_rule(999)
        states_after = [r.enabled for r in engine.rules]
        assert states_before == states_after

    def test_disabled_rule_is_skipped(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["score"] = -1  # would trigger score_invalid (rule index 1)
        engine.toggle_rule(1)
        result = validate_submission(engine, submission)
        assert "score_invalid" not in _error_codes(result)


# ---------------------------------------------------------------------------
# candidate_id
# ---------------------------------------------------------------------------

class TestCandidateId:
    def test_missing_candidate_id(self):
        engine = _engine()
        submission = _make_valid_submission()
        del submission["candidate_id"]
        result = validate_submission(engine, submission)
        assert "candidate_id_required" in _error_codes(result)

    def test_empty_string_candidate_id(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["candidate_id"] = ""
        result = validate_submission(engine, submission)
        assert "candidate_id_required" in _error_codes(result)

    def test_whitespace_only_candidate_id(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["candidate_id"] = "   "
        result = validate_submission(engine, submission)
        assert "candidate_id_required" in _error_codes(result)

    def test_non_string_candidate_id(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["candidate_id"] = 42
        result = validate_submission(engine, submission)
        assert "candidate_id_required" in _error_codes(result)

    def test_valid_candidate_id(self):
        engine = _engine()
        result = validate_submission(engine, _make_valid_submission())
        assert "candidate_id_required" not in _error_codes(result)


# ---------------------------------------------------------------------------
# score
# ---------------------------------------------------------------------------

class TestScore:
    def test_missing_score(self):
        engine = _engine()
        submission = _make_valid_submission()
        del submission["score"]
        result = validate_submission(engine, submission)
        assert "score_invalid" in _error_codes(result)

    def test_score_below_range(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["score"] = -1
        result = validate_submission(engine, submission)
        assert "score_invalid" in _error_codes(result)

    def test_score_above_range(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["score"] = 101
        result = validate_submission(engine, submission)
        assert "score_invalid" in _error_codes(result)

    def test_score_not_integer(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["score"] = 85.5
        result = validate_submission(engine, submission)
        assert "score_invalid" in _error_codes(result)

    @pytest.mark.parametrize("score", [0, 50, 100])
    def test_score_boundary_values_are_valid(self, score):
        engine = _engine()
        submission = _make_valid_submission()
        submission["score"] = score
        result = validate_submission(engine, submission)
        assert "score_invalid" not in _error_codes(result)


# ---------------------------------------------------------------------------
# completed
# ---------------------------------------------------------------------------

class TestCompleted:
    def test_completed_not_boolean(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["completed"] = "yes"
        result = validate_submission(engine, submission)
        assert "completed_invalid" in _error_codes(result)

    def test_completed_integer_is_invalid(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["completed"] = 1
        result = validate_submission(engine, submission)
        assert "completed_invalid" in _error_codes(result)

    def test_completed_missing_is_valid(self):
        engine = _engine()
        submission = _make_valid_submission()
        del submission["completed"]
        result = validate_submission(engine, submission)
        assert "completed_invalid" not in _error_codes(result)

    @pytest.mark.parametrize("value", [True, False])
    def test_completed_boolean_values_are_valid(self, value):
        engine = _engine()
        submission = _make_valid_submission()
        submission["completed"] = value
        result = validate_submission(engine, submission)
        assert "completed_invalid" not in _error_codes(result)


# ---------------------------------------------------------------------------
# tags
# ---------------------------------------------------------------------------

class TestTags:
    def test_tags_not_a_list(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["tags"] = "python"
        result = validate_submission(engine, submission)
        assert "tags_invalid" in _error_codes(result)

    def test_tags_item_not_string(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["tags"] = ["python", 123]
        result = validate_submission(engine, submission)
        assert "tags_item_invalid" in _error_codes(result)

    def test_tags_too_many(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["tags"] = ["a", "b", "c", "d", "e", "f"]
        result = validate_submission(engine, submission)
        assert "tags_too_many" in _error_codes(result)

    def test_tags_exactly_five_is_valid(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["tags"] = ["a", "b", "c", "d", "e"]
        result = validate_submission(engine, submission)
        assert "tags_too_many" not in _error_codes(result)

    def test_tags_missing_is_valid(self):
        engine = _engine()
        submission = _make_valid_submission()
        del submission["tags"]
        result = validate_submission(engine, submission)
        assert all("tags" not in c for c in _error_codes(result))

    def test_tags_empty_list_is_valid(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["tags"] = []
        result = validate_submission(engine, submission)
        assert all("tags" not in c for c in _error_codes(result))


# ---------------------------------------------------------------------------
# multiple errors
# ---------------------------------------------------------------------------

class TestMultipleErrors:
    def test_valid_submission_has_no_errors(self):
        result = validate_submission(_engine(), _make_valid_submission())
        assert result["errors"] == []

    def test_invalid_submission_collects_errors(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["candidate_id"] = ""
        submission["score"] = -5
        result = validate_submission(engine, submission)
        codes = _error_codes(result)
        assert "candidate_id_required" in codes
        assert "score_invalid" in codes

    def test_result_structure(self):
        result = validate_submission(_engine(), _make_valid_submission())
        assert isinstance(result, dict)
        assert "errors" in result
        assert isinstance(result["errors"], list)

    def test_error_dict_has_required_keys(self):
        engine = _engine()
        submission = _make_valid_submission()
        submission["score"] = -1
        result = validate_submission(engine, submission)
        for error in result["errors"]:
            assert {"code", "field", "message", "severity"} == set(error.keys())
