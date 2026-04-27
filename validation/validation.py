from typing import Any, Dict, List


class Issue():
    def __init__(self, code: str, field: str, message: str, severity: str) -> None:
        self.code = code
        self.field = field
        self.message = message
        self.severity = severity

    def to_dict(self) -> Dict[str, str]:
        return {
            "code": self.code,
            "field": self.field,
            "message": self.message,
            "severity": self.severity,
        }

def initialize_issues() -> Dict[str, Issue]:
    '''
    # candidate_id: required, non-empty string
    if (
        "candidate_id" not in submission
        or not isinstance(submission["candidate_id"], str)
        or not submission["candidate_id"].strip()
    ):
        errors.append("candidate_id is required and must be a non-empty string")
    
    '''
    return {
        "candidate_id_required": Issue(
            code="candidate_id_required",
            field="candidate_id",
            message="candidate_id is required and must be a non-empty string",
            severity="error"
        ),
        "score_invalid": Issue(
            code="score_invalid",
            field="score",
            message="score must be an integer between 0 and 100",
            severity="error"
        ),
        "completed_invalid": Issue(
            code="completed_invalid",
            field="completed",
            message="completed must be a boolean if provided",
            severity="warning"
        ),
        "tags_invalid": Issue(
            code="tags_invalid",
            field="tags",
            message="tags must be a list of strings with at most 5 items",
            severity="warning"
        ), 
        "tags_item_invalid": Issue(
            code="tags_item_invalid",
            field="tags",
            message="each tag must be a string",
            severity="warning"
        ),
        "tags_too_many": Issue(
            code="tags_too_many",
            field="tags",
            message="no more than 5 tags are allowed",
            severity="warning"
        ),
    }

def _validate_candidate_id(issues: Dict[str, Issue], submission: Dict[str, Any]) -> Issue|None:
    # candidate_id: required, non-empty string
    if (
        "candidate_id" not in submission
        or not isinstance(submission["candidate_id"], str)
        or not submission["candidate_id"].strip()
    ):
        return issues["candidate_id_required"]
    return None

def _validate_score(issues: Dict[str, Issue], submission: Dict[str, Any]) -> Issue|None:
    # score: required, integer between 0 and 100
    if "score" in submission:
        score = submission["score"]
        if not isinstance(score, int) or not (0 <= score <= 100):
            return issues["score_invalid"]
    else:
        return issues["score_invalid"]
    return None

def _validate_completed(issues: Dict[str, Issue], submission: Dict[str, Any]) -> Issue|None:
    # completed: optional, but if present must be a boolean
    if "completed" in submission and not isinstance(submission["completed"], bool):
        return issues["completed_invalid"]
    return None

def _validate_tags(issues: Dict[str, Issue], submission: Dict[str, Any]) -> List[Issue]:
    local_errors: List[Issue] = []
    # tags: optional list of strings, at most 5 items
    if "tags" in submission:
        tags = submission["tags"]
        if not isinstance(tags, list):
            local_errors.append(issues["tags_invalid"])
        else:
            for tag in tags:
                if not isinstance(tag, str):
                    local_errors.append(issues["tags_item_invalid"])
                    break
            if len(tags) > 5:
                local_errors.append(issues["tags_too_many"])
    return local_errors

class ValidationRule():
    def __init__(self, rule: callable, enabled: bool = True) -> None:
        self.rule = rule
        self.enabled = enabled

class ValidationEngine():
    def __init__(self, issues: Dict[str, Issue], rules:List[ValidationRule]) -> None:
        self.issues = issues
        self.rules: List[ValidationRule] = rules
        
    def add_rule(self, rule: callable) -> None:
        self.rules.append(ValidationRule(rule))
    
    def toggle_rule(self, index: int) -> None:
        if 0 <= index < len(self.rules):
            self.rules[index].enabled = not self.rules[index].enabled

def initialize_validation_engine() -> ValidationEngine:
    issues = initialize_issues()
    rules = [
        ValidationRule(lambda submission: _validate_candidate_id(issues, submission)),
        ValidationRule(lambda submission: _validate_score(issues, submission)),
        ValidationRule(lambda submission: _validate_completed(issues, submission)),
        ValidationRule(lambda submission: _validate_tags(issues, submission)),
    ]
    return ValidationEngine(issues, rules)


def validate_submission(validation_engine: ValidationEngine, submission: Dict[str, Any]) -> Dict[str, List[Dict[str, str]]]:
    """Validate a single assessment submission.

    The current implementation returns a dictionary with a single key
    "errors" that maps to a list of human-readable error messages.
    If the list is empty, the submission is considered valid.
    """
    errors: List[str] = []
    print(validation_engine)
    rules = validation_engine.rules
    for rule in rules:
        if rule.enabled:
            result = rule.rule(submission)
            if result is not None:
                if isinstance(result, list):
                    for item in result:
                        if item is not None:
                            errors.append(item.to_dict())
                else:
                    errors.append(result.to_dict())

    errors = [error for error in errors if error is not None]

    return {"errors": errors}
