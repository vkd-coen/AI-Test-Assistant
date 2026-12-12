"""Command line entry point.

    python -m ai_test_gen data/stories/checkout_discount.txt --mock
    python -m ai_test_gen data/stories/checkout_discount.txt        # real Claude on Bedrock
"""
import argparse
import json
from pathlib import Path

from .generator import generate_feature
from .kpi import compute_kpis, render_report
from .llm import BedrockClaudeClient, MockLLMClient
from .step_registry import load_step_definitions
from .validator import validate_feature

DEFAULT_STEPS = "data/step_definitions/checkout.steps.ts"
DEFAULT_EXAMPLE = "data/features/checkout.feature"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Gherkin tests from a user story.")
    parser.add_argument("story", help="text file with the user story")
    parser.add_argument("--steps", default=DEFAULT_STEPS, help="step definitions file (.steps.ts)")
    parser.add_argument("--example", default=DEFAULT_EXAMPLE, help="example feature file for the prompt")
    parser.add_argument("--out", default="reports", help="output folder")
    parser.add_argument("--mock", action="store_true", help="use the mock LLM (no AWS needed)")
    args = parser.parse_args(argv)

    story = Path(args.story).read_text(encoding="utf-8")
    steps = load_step_definitions(args.steps)
    example = Path(args.example).read_text(encoding="utf-8")

    # The mock simply returns the example feature, which is enough to try the pipeline.
    llm = MockLLMClient(example) if args.mock else BedrockClaudeClient()
    feature = generate_feature(story, steps, llm, examples=[example])

    result = validate_feature(feature, steps)
    kpis = compute_kpis(result)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    name = Path(args.story).stem
    (out / f"{name}.feature").write_text(feature, encoding="utf-8")
    (out / f"{name}.report.md").write_text(render_report(story, kpis, result), encoding="utf-8")
    (out / f"{name}.kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    print(json.dumps(kpis, indent=2))
    return 0 if result.is_valid else 1
