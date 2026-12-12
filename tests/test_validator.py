from pathlib import Path

from ai_test_gen.kpi import compute_kpis
from ai_test_gen.step_registry import load_step_definitions
from ai_test_gen.validator import validate_feature

STEPS = load_step_definitions("data/step_definitions/checkout.steps.ts")


def test_existing_checkout_feature_is_fully_valid():
    # The hand-written feature already runs in the Playwright suite, so every step must match.
    feature = Path("data/features/checkout.feature").read_text(encoding="utf-8")
    result = validate_feature(feature, STEPS)
    assert result.scenario_count == 3
    assert result.invalid_steps == []
    assert compute_kpis(result)["step_reuse_rate"] == 1.0


def test_invented_step_is_reported():
    feature = """Feature: Cart
  Scenario: Remove a product
    Given I am logged in as the standard user
    When I add "Sauce Labs Backpack" to the cart
    And I remove "Sauce Labs Backpack" from the cart
    Then the cart badge shows 0
"""
    result = validate_feature(feature, STEPS)
    assert not result.is_valid
    assert [s.text for s in result.invalid_steps] == ['I remove "Sauce Labs Backpack" from the cart']
    assert result.invalid_steps[0].keyword == "When"  # "And" takes the keyword before it
    assert compute_kpis(result)["step_reuse_rate"] == 0.75


def test_feature_without_scenarios_is_not_valid():
    assert not validate_feature("Feature: Empty\n", STEPS).is_valid
