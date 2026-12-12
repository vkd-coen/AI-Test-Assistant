import json

from ai_test_gen.cli import main
from ai_test_gen.generator import generate_feature
from ai_test_gen.llm import MockLLMClient
from ai_test_gen.step_registry import load_step_definitions

STEPS = load_step_definitions("data/step_definitions/checkout.steps.ts")

MOCK_ANSWER = """```gherkin
Feature: Multi-product checkout
  Scenario: Buy two products in one order
    Given I am logged in as the standard user
    When I add "Sauce Labs Backpack" to the cart
    And I add "Sauce Labs Bike Light" to the cart
    Then the cart badge shows 2
```"""


def test_prompt_contains_story_and_step_definitions():
    llm = MockLLMClient(MOCK_ANSWER)
    generate_feature("As a customer I want to buy two products", STEPS, llm)
    assert "As a customer I want to buy two products" in llm.last_prompt
    assert "- When I add {string} to the cart" in llm.last_prompt


def test_code_fences_are_removed():
    feature = generate_feature("story", STEPS, MockLLMClient(MOCK_ANSWER))
    assert "```" not in feature
    assert feature.startswith("Feature: Multi-product checkout")


def test_cli_with_mock_writes_feature_report_and_kpis(tmp_path):
    exit_code = main(["data/stories/checkout_discount.txt", "--mock", "--out", str(tmp_path)])
    assert exit_code == 0
    kpis = json.loads((tmp_path / "checkout_discount.kpis.json").read_text())
    assert kpis["step_reuse_rate"] == 1.0
    assert (tmp_path / "checkout_discount.feature").exists()
    assert "Step-reuse rate" in (tmp_path / "checkout_discount.report.md").read_text()
