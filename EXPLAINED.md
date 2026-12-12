# How the code works, step by step

This file is for me (Viktor), to make sure I can explain every part in an interview. It is not needed to run the project, so you can keep it out of the repo if you like.

## 1. `ai_test_gen/step_registry.py`: what steps exist?

Goal: get the list of real steps from `checkout.steps.ts`.

1. `STEP_CALL` is a regular expression that finds text like `When('I add {string} to the cart'`. It captures two things: the keyword (`When`) and the text between the single quotes. `\s*` allows a line break after `When(`, which happens in the long checkout step.
2. `load_step_definitions()` reads the file as a string and runs `findall`, which returns a list of `(keyword, pattern)` pairs. For each pair it makes a `StepDefinition`.
3. `StepDefinition` is a `@dataclass`: a small class where Python writes the `__init__` for you. It holds the keyword, the readable pattern and a compiled regex.
4. `expression_to_regex()` turns `I add {string} to the cart` into a regex:
   - `re.escape` first makes every character literal (so a `.` or `(` in a step doesn't act as regex syntax).
   - Then `{string}` is replaced by `"(?:[^"]*)"`, which means "a double quote, any characters except a quote, a double quote".
   - `{int}` becomes "a number, or a `<placeholder>`". The placeholder part is for `Scenario Outline` steps like `the cart badge shows <count>`.
5. `matches()` uses `fullmatch`, so the **whole** step text must match, not just part of it.

## 2. `ai_test_gen/llm.py`: talking to Claude (or pretending to)

1. `LLMClient` is a `Protocol`: it only says "anything with a `generate(system, prompt)` method that returns a string counts as an LLM client". That's why the generator works with both the real and the fake client.
2. `BedrockClaudeClient`:
   - `import boto3` is inside `__init__`, so the tests never need boto3 or AWS.
   - `boto3.Session(profile_name="ai-test-gen")` uses the credentials that `aws login --profile ai-test-gen` saved. Nothing secret is in the code.
   - `client.converse(...)` is the Bedrock **Converse API**: one call with a `system` prompt, a list of `messages` and `inferenceConfig` (max tokens).
   - The answer is in `response["output"]["message"]["content"][0]["text"]`.
   - The model ID comes from the `BEDROCK_MODEL_ID` environment variable, so you can change model without changing code. Check the exact ID in the Bedrock console.
3. `MockLLMClient` returns a fixed answer and saves the last prompt in `last_prompt`, so a test can check what would have been sent.

## 3. `ai_test_gen/generator.py`: building the prompt

1. `SYSTEM_PROMPT` tells the model its role and the main rule: only use the existing steps.
2. `build_prompt()` puts three things together: the user story, the list of step definitions (one per line, like `- When I add {string} to the cart`) and example feature files.
3. The examples are where **retrieval** will plug in later: Titan embeddings + Chroma will choose the most similar existing stories. In v1 we simply pass `checkout.feature`.
4. `strip_code_fences()` removes ```` ``` ```` lines in case the model wraps its answer in Markdown.
5. `generate_feature()` = build prompt → call LLM → clean the answer.

## 4. `ai_test_gen/validator.py`: is the generated test real?

1. It reads the feature line by line. `enumerate(..., start=1)` gives line numbers starting at 1.
2. A line starting with `Scenario:` or `Scenario Outline:` adds 1 to `scenario_count`.
3. `line.partition(" ")` splits `When I add "X" to the cart` into the first word (`When`) and the rest (the step text). Lines that don't start with a step keyword (Feature, Examples, table rows, blank lines) are skipped.
4. `And` / `But` take the keyword of the step before them, so `And I finish the order` after a `When` counts as a `When`.
5. `next((s for s in steps if s.matches(text)), None)` returns the first step definition that matches, or `None` if none does.
6. Every step becomes a `StepResult`. `ValidationResult.is_valid` is true only if there is at least one scenario and no invalid step.

## 5. `ai_test_gen/kpi.py`: the numbers

- **Step-reuse rate** = steps that match an existing definition ÷ all generated steps. 100% means the model only used steps that already have Playwright code behind them.
- `render_report()` builds a Markdown table, plus a list of invalid steps with their line numbers.

## 6. `ai_test_gen/cli.py` and `__main__.py`: running it

- `argparse` reads the command line: the story file, `--mock`, `--steps`, `--example`, `--out`.
- With `--mock`, the fake LLM returns `checkout.feature`, so you can run the whole pipeline without AWS.
- It writes three files to `reports/` and prints the KPIs.
- It returns exit code `0` if the feature is valid and `1` if not, so a CI pipeline could fail on bad output.
- `__main__.py` is what makes `python -m ai_test_gen ...` work.

## 7. Tests (`tests/`)

- `test_step_registry.py`: 7 definitions are found (including the multi-line one), `{string}` needs quotes, `{int}` accepts numbers and `<placeholders>`.
- `test_validator.py`: your real `checkout.feature` is 100% valid (good sanity check: it already runs in Playwright); an invented step (`I remove ... from the cart`) is caught with the right keyword; reuse rate is 75% (3 of 4).
- `test_generator.py`: the prompt contains the story and the steps, code fences are removed, and the CLI with `--mock` writes the three output files.
- `pytest.ini` tells pytest where the tests are and to import `ai_test_gen` from the project root.

## 8. CI (`.github/workflows/tests.yml`)

On every push: check out the code, install Python 3.12, `pip install -r requirements.txt`, run `pytest -v`. No AWS secrets are used anywhere.

## 9. Push it to GitHub

1. On github.com, create a new **empty** repository named `ai-test-case-generator` (no README, no .gitignore, no licence, since we already have them).
2. Download the `ai-test-case-generator` folder, open a terminal inside it, then:

```bash
# optional: check it works on your machine first
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -v

# create the repo and the first commit
git init
git add .
git status                          # check: no .env, no .aws, no .venv in the list
git commit -m "Initial version: Gherkin generation, step validator, KPI report"
git branch -M main
git remote add origin https://github.com/vkd-coen/ai-test-case-generator.git
git push -u origin main
```

3. Open the **Actions** tab on GitHub: the `tests` workflow should go green within a minute.

## 10. For the CV (honest version)

**AI Test Case Generator** (Python, Amazon Bedrock, pytest, GitHub Actions), *in progress*
- Generates Gherkin scenarios from user stories with Claude on Amazon Bedrock (Converse API) and validates every step against existing Playwright step definitions, reporting a step-reuse KPI.
- pytest suite with a mock LLM and GitHub Actions CI, so tests run without cloud credentials.

Only add "Titan embeddings / Chroma / OpenSearch" once retrieval is built, and only say "Claude on Bedrock" after you have run it once for real with `aws login`.
