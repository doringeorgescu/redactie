"""Limita de apeluri, verificată cu un model fals care cere 7 apeluri deodată (fără cost)."""

import asyncio
import os

os.environ.setdefault("GEMINI_MODEL", "gemini-3.1-flash-lite")

from google.adk.agents import Agent  # noqa: E402
from google.adk.models import BaseLlm, LlmResponse  # noqa: E402
from google.genai import types  # noqa: E402

from redactie import pipeline  # noqa: E402
from redactie.agents.bs_detector.tools import get_article_text  # noqa: E402


class FakeModel(BaseLlm):
    model: str = "fals"

    async def generate_content_async(self, llm_request, stream=False):
        last = llm_request.contents[-1].parts
        if any(p.function_response for p in last):
            parts = [types.Part(text="gata")]
        else:
            call = types.FunctionCall(name="get_article_text", args={"article_id": 999})
            parts = [types.Part(function_call=call) for _ in range(7)]
        yield LlmResponse(content=types.Content(role="model", parts=parts))


def test_tool_refuses_after_five_calls():
    agent = Agent(name="t", model=FakeModel(), tools=[get_article_text])
    events = []
    asyncio.run(pipeline.run_agent(agent, {"article_ids": []}, "x", pipeline.Usage(), events=events))
    messages = [p.function_response.response["message"]
                for e in events for p in (e.content.parts or []) if p.function_response]
    assert sum("Limita" in m for m in messages) == 2
