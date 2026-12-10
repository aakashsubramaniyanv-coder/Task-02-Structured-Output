"""
Task 02 - Structured Output
Author: Aakash Subramaniyan V

A compact, GitHub-friendly implementation:
- Defines a JSON Schema contract
- Validates model output
- Retries with repair instructions when output is invalid
- Includes an offline demo mode

Install:
    pip install openai jsonschema

Run offline:
    python structured_output.py --demo

Run with OpenAI:
    # Windows PowerShell:
    $env:OPENAI_API_KEY="your_api_key"
    python structured_output.py --text "Prepare a report by Friday. Priority is high."
"""

import argparse
import json
import os
from typing import Optional

from jsonschema import Draft202012Validator, FormatChecker


# 1. JSON Schema: the exact structure the output must follow.
TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string", "minLength": 1, "maxLength": 120},
        "description": {"type": "string", "minLength": 1, "maxLength": 500},
        "priority": {"type": "string", "enum": ["low", "medium", "high"]},
        "due_date": {"type": ["string", "null"], "format": "date"},
        "tags": {
            "type": "array",
            "items": {"type": "string", "minLength": 1},
            "maxItems": 10,
            "uniqueItems": True,
        },
    },
    "required": ["title", "description", "priority", "due_date", "tags"],
    "additionalProperties": False,
}


class OutputValidationError(ValueError):
    """Raised when a response is not valid JSON matching TASK_SCHEMA."""


# 2. Validation: reject malformed JSON and schema mismatches.
def validate_output(raw_text: str) -> dict:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as error:
        raise OutputValidationError(f"Invalid JSON: {error}") from error

    validator = Draft202012Validator(
        TASK_SCHEMA, format_checker=FormatChecker()
    )
    errors = sorted(validator.iter_errors(data), key=lambda item: list(item.path))

    if errors:
        details = "; ".join(
            f"{'.'.join(map(str, error.path)) or '<root>'}: {error.message}"
            for error in errors
        )
        raise OutputValidationError(f"Schema validation failed: {details}")

    return data


# 3. Model call. The import is delayed so demo mode works without the SDK.
def ask_model(
    source_text: str,
    previous_output: Optional[str] = None,
    previous_error: Optional[str] = None,
) -> str:
    try:
        from openai import OpenAI
    except ImportError as error:
        raise RuntimeError("Install the OpenAI package: pip install openai") from error

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("Set the OPENAI_API_KEY environment variable first.")

    repair_message = ""
    if previous_output is not None:
        repair_message = (
            "\nYour previous answer was invalid. Fix it and return the complete "
            f"correct JSON object.\nValidation error: {previous_error}"
            f"\nPrevious output: {previous_output}"
        )

    client = OpenAI()
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract one task from the user's text. Return only JSON that "
                    "matches the provided schema. Do not invent a due date; use null "
                    "when none is stated. Use YYYY-MM-DD for dates."
                    + repair_message
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Input:\n{source_text}\n\n"
                    f"Required schema:\n{json.dumps(TASK_SCHEMA)}"
                ),
            },
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "task_output",
                "strict": True,
                "schema": TASK_SCHEMA,
            },
        },
    )

    result = response.choices[0].message.content
    if not result:
        raise OutputValidationError("The model returned an empty response.")
    return result


# 4. Retry/repair: never return invalid data as a successful result.
def generate_valid_output(source_text: str, max_retries: int = 2, demo: bool = False) -> dict:
    if not source_text.strip():
        raise ValueError("Input text cannot be empty.")

    previous_output = None
    previous_error = None

    for attempt in range(max_retries + 1):
        if demo:
            # Local sample response: demonstrates the validation path offline.
            raw_output = json.dumps({
                "title": "Prepare a project report",
                "description": source_text.strip()[:500],
                "priority": "high",
                "due_date": None,
                "tags": ["project", "report"],
            })
        else:
            raw_output = ask_model(source_text, previous_output, previous_error)

        try:
            return validate_output(raw_output)
        except OutputValidationError as error:
            previous_output = raw_output
            previous_error = str(error)
            if attempt == max_retries:
                raise OutputValidationError(
                    f"Failed after {max_retries + 1} attempts. Last error: {error}"
                ) from error

    raise RuntimeError("Unexpected retry state.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate validated structured JSON.")
    parser.add_argument(
        "--text",
        default="Prepare a project report by Friday. Priority is high.",
        help="Text to convert into structured task data.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run an offline demonstration without an API key.",
    )
    parser.add_argument("--retries", type=int, default=2)
    args = parser.parse_args()

    result = generate_valid_output(args.text, args.retries, args.demo)
    print("SUCCESS: Valid JSON output")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
