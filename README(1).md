# Task 02 — Structured Output

**Author:** Aakash Subramaniyan V  
**Platform:** UpStartInterns  
**Due date:** 16 December 2026

## What this project does

Converts plain text into structured task JSON and ensures the result follows a defined contract.

### Requirements covered

- **Schema:** `TASK_SCHEMA` defines required fields, types, allowed priority values, date format, and restrictions on extra fields.
- **Validation:** `validate_output()` rejects malformed JSON and schema mismatches.
- **Retry/repair:** `generate_valid_output()` retries invalid model responses and supplies the previous response plus validation error to the model.
- **Typed/structured result:** Successful output is returned as a Python dictionary with the schema-defined fields. Invalid output is never returned as success.

## Files

- `structured_output.py` — complete application in one file, easiest to upload to GitHub.

## Run offline

```bash
pip install jsonschema
python structured_output.py --demo
```

## Run with OpenAI

```bash
pip install openai jsonschema
```

Set your API key (do not commit it to GitHub).

**Windows PowerShell**
```powershell
$env:OPENAI_API_KEY="your_api_key"
python structured_output.py --text "Prepare a report by Friday. Priority is high."
```

**macOS / Linux**
```bash
export OPENAI_API_KEY="your_api_key"
python structured_output.py --text "Prepare a report by Friday. Priority is high."
```

Optional settings:
- `OPENAI_MODEL` (default: `gpt-4o-mini`)
- `--retries 2` (default: two retries after the first attempt)

## Example output

```json
{
  "title": "Prepare a project report",
  "description": "Prepare a project report by Friday. Priority is high.",
  "priority": "high",
  "due_date": null,
  "tags": ["project", "report"]
}
```

The offline demo uses a fixed sample response to demonstrate validation without an API key. Live mode uses the OpenAI API.
