"""
High-level flow:
1. parse OpenAPI -> llm_schema.json (use parse_openapi.py)
2. call LLM with a prompt template that instructs it to produce pytest tests or a Postman collection export (we show the pytest case).
3. save python tests to a tests/ directory, or save Postman collection JSON.

This file shows a small orchestration and the prompt template to give the LLM.
"""

import json
from pathlib import Path
from llm_interface import call_llm

PROMPT_TEMPLATE = """
You are an expert test generator. Input: an OpenAPI-derived JSON schema (attached). Produce:
- A pytest test module string that uses `requests` to call the API endpoints.
- Tests must include: a happy-path test for each endpoint, a boundary-value test for numeric/string parameters, an authentication scenario where applicable, and a contract validation that checks response status and JSON shape (keys only).
- The test should use environment variables for base URL and auth token (os.environ['API_BASE'] and os.environ.get('API_TOKEN')).
- Output ONLY Python code. Do not include explanation.

Schema:
{schema}
"""


def generate_pytest_from_schema(schema: dict, model: str = "gpt-4o-mini"):
    prompt = PROMPT_TEMPLATE.format(schema=json.dumps(schema))
    resp = call_llm(prompt=prompt, model=model, max_tokens=1500)
    text = resp["text"]
    # Save to file
    out = Path("generated_tests")
    out.mkdir(exist_ok=True)
    Path(out / "test_generated_api.py").write_text(text, encoding="utf-8")
    print("Saved generated tests to generated_tests/test_generated_api.py")
    return text
