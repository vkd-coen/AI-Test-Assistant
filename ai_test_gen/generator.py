"""Build the prompt and ask the LLM for a Gherkin feature."""
from .llm import LLMClient
from .step_registry import StepDefinition

SYSTEM_PROMPT = (
    "You are a QA engineer who writes Gherkin (Cucumber) feature files for a Playwright-BDD suite. "
    "Only use steps from the list of existing step definitions you are given, with the parameters "
    "filled in. {string} means a value in double quotes, {int} means a whole number. "
    "Cover the happy path and the important negative cases. "
    "Reply with the feature file only, without Markdown code fences."
)


def build_prompt(user_story: str, steps: list[StepDefinition], examples: list[str] | None = None) -> str:
    step_list = "\n".join(f"- {s.keyword} {s.pattern}" for s in steps)
    prompt = f"User story:\n{user_story.strip()}\n\nExisting step definitions:\n{step_list}\n"
    # v1: "retrieval" is just the example features we pass in.
    # Later: Titan embeddings + Chroma pick the most similar stories automatically.
    for example in examples or []:
        prompt += f"\nExample of an existing feature file:\n{example.strip()}\n"
    return prompt


def strip_code_fences(text: str) -> str:
    """Remove ```gherkin ... ``` fences in case the model adds them anyway."""
    lines = [line for line in text.strip().splitlines() if not line.strip().startswith("```")]
    return "\n".join(lines).strip() + "\n"


def generate_feature(user_story: str, steps: list[StepDefinition], llm: LLMClient,
                     examples: list[str] | None = None) -> str:
    prompt = build_prompt(user_story, steps, examples)
    return strip_code_fences(llm.generate(SYSTEM_PROMPT, prompt))
