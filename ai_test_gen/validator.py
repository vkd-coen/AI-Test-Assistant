"""Check that every step in a generated feature matches a real step definition.

This is what keeps the AI honest: a step the model invents has no code behind it,
so it would fail when Playwright runs it.
"""
from dataclasses import dataclass, field

from .step_registry import StepDefinition

STEP_KEYWORDS = ("Given", "When", "Then", "And", "But")


@dataclass
class StepResult:
    line_number: int
    keyword: str        # the keyword the step actually counts as (And/But resolved)
    text: str
    matched_pattern: str | None   # None means no step definition matched

    @property
    def valid(self) -> bool:
        return self.matched_pattern is not None


@dataclass
class ValidationResult:
    steps: list[StepResult] = field(default_factory=list)
    scenario_count: int = 0

    @property
    def invalid_steps(self) -> list[StepResult]:
        return [s for s in self.steps if not s.valid]

    @property
    def is_valid(self) -> bool:
        return self.scenario_count > 0 and not self.invalid_steps


def validate_feature(feature_text: str, steps: list[StepDefinition]) -> ValidationResult:
    result = ValidationResult()
    previous_keyword = "Given"

    for line_number, raw_line in enumerate(feature_text.splitlines(), start=1):
        line = raw_line.strip()
        if line.startswith(("Scenario:", "Scenario Outline:")):
            result.scenario_count += 1
            continue

        first_word, _, step_text = line.partition(" ")
        if first_word not in STEP_KEYWORDS:
            continue  # Feature, Background, Examples, tables, comments, blank lines

        # "And" and "But" repeat the keyword of the step before them.
        keyword = previous_keyword if first_word in ("And", "But") else first_word
        previous_keyword = keyword

        # playwright-bdd matches on text, so we compare against every definition.
        match = next((s for s in steps if s.matches(step_text)), None)
        result.steps.append(
            StepResult(line_number, keyword, step_text, match.pattern if match else None)
        )
    return result
