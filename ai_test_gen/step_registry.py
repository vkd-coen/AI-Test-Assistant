"""Read Playwright-BDD step definitions and turn each one into a regex.

A step definition in checkout.steps.ts looks like:
    When('I add {string} to the cart', async (...) => { ... });

We only need the keyword (When) and the pattern text ('I add {string} to the cart').
"""
import re
from dataclasses import dataclass
from pathlib import Path

# Finds Given('...'), When('...') or Then('...') and captures the keyword and the text.
# \s* allows a line break between "When(" and the pattern (as in the checkout step).
STEP_CALL = re.compile(r"\b(Given|When|Then)\(\s*'([^']+)'")

# Cucumber expression parameters -> regex.
# A "<placeholder>" is also accepted so Scenario Outline steps validate.
PARAMETERS = {
    "{string}": r'"(?:[^"]*)"',
    "{int}": r"(?:-?\d+|<[^>]+>)",
}


@dataclass
class StepDefinition:
    keyword: str   # "Given", "When" or "Then"
    pattern: str   # the human-readable text, e.g. 'I add {string} to the cart'
    regex: re.Pattern

    def matches(self, step_text: str) -> bool:
        return self.regex.fullmatch(step_text) is not None


def expression_to_regex(pattern: str) -> re.Pattern:
    """Convert 'I add {string} to the cart' into a regex that matches real step text."""
    # Escape everything first, so characters like "." or "(" are matched literally...
    regex = re.escape(pattern)
    # ...then swap the escaped parameters back in as regex pieces.
    for param, replacement in PARAMETERS.items():
        regex = regex.replace(re.escape(param), replacement)
    return re.compile(regex)


def load_step_definitions(path: str | Path) -> list[StepDefinition]:
    """Return every step definition found in one .steps.ts file."""
    source = Path(path).read_text(encoding="utf-8")
    return [
        StepDefinition(keyword, pattern, expression_to_regex(pattern))
        for keyword, pattern in STEP_CALL.findall(source)
    ]
