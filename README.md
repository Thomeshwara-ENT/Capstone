# API Test Generator (starter)

Overview:
- Parse an OpenAPI/Swagger spec (JSON/YAML) and produce an LLM-friendly schema.
- Use an LLM to render pytest tests or a Postman collection.
- Export Postman collection JSON and run with Newman, or run pytest.

Quickstart:
1. Install deps:
   pip install -r requirements.txt

2. Parse an OpenAPI file:
   python parse_openapi.py path/to/openapi.yaml -o llm_schema.json

3. Wire your LLM:
   Implement llm_interface.call_llm(...) for your provider (OpenAI or Anthropic/Claude).

4. Generate tests (after wiring LLM):
   python -c "from generate_tests import generate_pytest_from_schema; import json; s=json.load(open('llm_schema.json')); generate_pytest_from_schema(s)"

5. Export Postman (optional):
   python -c "from postman_exporter import build_postman_collection, save_collection; import json; s=json.load(open('llm_schema.json')); save_collection(build_postman_collection(s, 'my-collection'), 'postman_collection.json')"

6. Run Postman collection with Newman:
   newman run postman_collection.json --env-var "baseUrl=https://api.example.com" --env-var "authToken=..."
   
7. Run pytest:
   export API_BASE=https://api.example.com
   export API_TOKEN=xxxx
   pytest generated_tests -q

Next steps:
- Improve schema extraction for examples, more precise request/response shapes, and parameter examples.
- Add a suite of prompt templates for boundary-value generation, auth combos, and contract tests.
- Add an optional local test writer that converts the LLM output into multiple small test functions (split by endpoint & scenario).
- Implement LLM provider connectors for OpenAI and Anthropic (Claude), and add rate/temperature controls.
- Add CI job to run generated tests against a staging URL (configure with secrets).
