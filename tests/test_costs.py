from types import SimpleNamespace

import pytest

from redactie import costs


def test_estimate_cost_counts_thinking_and_tool_tokens():
    usage = SimpleNamespace(
        prompt_token_count=900_000, tool_use_prompt_token_count=100_000,
        candidates_token_count=600_000, thoughts_token_count=400_000,
    )
    assert costs.estimate_cost("gemini-2.5-flash-lite", usage) == pytest.approx(0.50)


def test_missing_counts_are_zero():
    usage = SimpleNamespace(prompt_token_count=10, candidates_token_count=None)
    assert costs.token_counts(usage) == (10, 0)


def test_unknown_model_is_an_error():
    with pytest.raises(KeyError):
        costs.estimate_cost("model-inexistent", SimpleNamespace())
