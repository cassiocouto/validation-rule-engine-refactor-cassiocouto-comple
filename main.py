import json
from typing import Any, Dict

from validation.validation import initialize_validation_engine, validate_submission


def main() -> None:
    sample_submission: Dict[str, Any] = {
        "candidate_id": "cand_123",
        "score": 105,
        "completed": True,
        "tags": ["python", "backend", "api", "testing", "validation", "extra_tag"],
    }

    validation_engine = initialize_validation_engine()
    result = validate_submission(validation_engine, sample_submission)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
