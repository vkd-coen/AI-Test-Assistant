# AI Test Case Generator

![tests](https://github.com/vkd-coen/ai-test-case-generator/actions/workflows/tests.yml/badge.svg)

> **Status: in progress.** This is an early first version. Generation, validation and the KPI report work; retrieval (embeddings + vector DB) is not built yet.

Turns a **user story** into **Gherkin scenarios** that only use step definitions that already exist in my [Playwright E2E test suite](https://github.com/vkd-coen/playwright-e2e-test-suite), then measures how well the generated tests reuse those steps.

## How it works (v1)

```
user story ──► prompt (story + existing step definitions + example feature)
           ──► Claude on Amazon Bedrock (Converse API, boto3)
           ──► generated .feature file
           ──► validator: does every step match a real step definition?
           ──► KPI report (step-reuse rate, scenarios, invalid steps)
```

- **Step registry** reads `Given/When/Then('...')` calls from a Playwright-BDD `.steps.ts` file and turns each Cucumber expression (`{string}`, `{int}`) into a regex.
- **Validator** checks every generated step against that registry. A step the model invents has no code behind it, so it is reported instead of failing later in Playwright.
- **Mock LLM**: tests and CI use a fake LLM, so they run without AWS and without any credentials.

## Roadmap

- [x] Prompt building and generation through Claude on Bedrock (Converse API)
- [x] Step-definition validator and KPI report (step-reuse rate)
- [x] pytest suite with a mock LLM, GitHub Actions CI
- [ ] Retrieval: Amazon Titan embeddings + Chroma, behind an interface so OpenSearch can replace it
- [ ] Run generated features in the Playwright suite and report the pass rate
- [ ] Stretch: AI triage of failed tests

## Project layout

```
ai_test_gen/
  step_registry.py   parse .steps.ts files into regex step definitions
  llm.py             BedrockClaudeClient (Converse API) and MockLLMClient
  generator.py       build the prompt, call the LLM, clean the answer
  validator.py       match every generated step to a step definition
  kpi.py             KPIs and Markdown report
  cli.py             command line entry point
data/
  step_definitions/  checkout.steps.ts (copied from the Playwright suite)
  features/          checkout.feature (example given to the model)
  stories/           sample user stories
tests/               pytest (no AWS needed)
```

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -v                                                    # tests, mock LLM
python -m ai_test_gen data/stories/checkout_discount.txt --mock   # full pipeline, no AWS
```

Output goes to `reports/`: the `.feature`, a Markdown report and a `kpis.json`.

### With Claude on Amazon Bedrock

Authentication uses short-lived credentials from the AWS CLI. No access keys are stored in this repo.

```bash
aws login --profile ai-test-gen
export BEDROCK_MODEL_ID=<model id from the Bedrock console>   # optional
python -m ai_test_gen data/stories/checkout_discount.txt
```

`AWS_PROFILE` (default `ai-test-gen`) and `AWS_REGION` (default `us-east-1`) can also be set.

## Tech

Python · Amazon Bedrock (Claude, Converse API) · boto3 · Gherkin / Playwright-BDD · pytest · GitHub Actions
