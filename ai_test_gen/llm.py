"""LLM clients. Both have the same method, generate(system, prompt) -> str,
so the rest of the code doesn't care which one it is talking to."""
import os
from typing import Protocol


class LLMClient(Protocol):
    def generate(self, system: str, prompt: str) -> str: ...


class BedrockClaudeClient:
    """Calls Claude on Amazon Bedrock with the Converse API (boto3).

    Credentials are NOT in the code. boto3 picks them up from the AWS profile
    created by `aws login --profile ai-test-gen`.
    """

    def __init__(self, model_id: str | None = None, profile: str | None = None, region: str | None = None):
        import boto3  # imported here so tests with the mock don't need AWS at all

        # Check the exact model ID in the Bedrock console (Model catalog).
        self.model_id = model_id or os.environ.get("BEDROCK_MODEL_ID", "us.anthropic.claude-opus-5-5")
        session = boto3.Session(
            profile_name=profile or os.environ.get("AWS_PROFILE", "ai-test-gen"),
            region_name=region or os.environ.get("AWS_REGION", "us-east-1"),
        )
        self.client = session.client("bedrock-runtime")

    def generate(self, system: str, prompt: str) -> str:
        response = self.client.converse(
            modelId=self.model_id,
            system=[{"text": system}],
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": 2000},
        )
        # The answer is the first text block of the assistant message.
        return response["output"]["message"]["content"][0]["text"]


class MockLLMClient:
    """Fake LLM for tests and CI: returns a fixed answer and remembers the prompt."""

    def __init__(self, canned_response: str):
        self.canned_response = canned_response
        self.last_prompt: str | None = None

    def generate(self, system: str, prompt: str) -> str:
        self.last_prompt = prompt
        return self.canned_response
