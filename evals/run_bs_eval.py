"""Precizie și recall pe categorii pentru detectorul de BS.

    .venv/bin/python -m evals.run_bs_eval [repetări]
"""

import asyncio
import json
import sys
from collections import Counter

from google.adk.agents import Agent
from google.adk.tools import ToolContext
from google.adk.workflow import START, Workflow

from redactie import pipeline, text, validation
from redactie.agents.bs_detector import agent as detector
from redactie.settings import ROOT


def build_detector(articles: dict) -> Workflow:
    """Același detector, dar unealta citește din cazul de test, nu din baza de date."""

    def get_article_text(article_id: int, tool_context: ToolContext) -> dict:
        """Citește textul unui articol din povestea analizată.

        Args:
            article_id: id-ul articolului, din lista primită.
        """
        article = articles.get(article_id)
        if article is None:
            return {"status": "error", "message": "Articol inexistent."}
        return {"status": "ok", "source": article["source"], "url": article["url"],
                "text": text.visible(article["title"], article["text"])}

    researcher = Agent(
        name="bs_researcher", model=detector.bs_researcher.model,
        generate_content_config=detector.bs_researcher.generate_content_config,
        instruction=detector.bs_researcher.instruction,
        tools=[get_article_text], output_key="bs_notes",
    )
    return Workflow(name="bs_eval", edges=[(START, researcher, detector.bs_formatter.clone())])


async def run_case(case: dict, usage: pipeline.Usage) -> set[str]:
    articles = {
        number: {**a, "url": f"https://exemplu.ro/{case['id']}/{a['source']}"}
        for number, a in enumerate(case["articles"], 1)
    }
    state = await pipeline.run_agent(
        build_detector(articles),
        {"article_index": "\n".join(f"{n} | {a['source']} | {a['url']} | {a['title']}"
                                    for n, a in articles.items()),
         "today": "2026-12-16"},
        "Analizează povestea.", usage,
    )
    report = validation.validate_bs_report(
        state["bs_report"],
        {a["source"]: text.visible(a["title"], a["text"]) for a in articles.values()},
        {a["source"]: a["url"] for a in articles.values()},
    )
    return {flag["category"] for flag in report["flags"]}


async def main(repeats: int) -> None:
    cases = json.loads((ROOT / "evals" / "bs_cases.json").read_text(encoding="utf-8"))
    usage = pipeline.Usage()
    hit, false_alarm, missed = Counter(), Counter(), Counter()
    for round_number in range(repeats):
        for case in cases:
            found, expected = await run_case(case, usage), set(case["expected"])
            hit.update(found & expected)
            false_alarm.update(found - expected)
            missed.update(expected - found)
            if found != expected:
                print(f"  [{round_number + 1}] {case['id']}: așteptat {sorted(expected)}, "
                      f"găsit {sorted(found)}")

    def ratio(a: int, b: int) -> str:
        return f"{a / (a + b):.0%}" if a + b else "  -"

    print(f"\n{'categorie':26}{'precizie':>9}{'recall':>8}")
    for category in sorted(hit | false_alarm | missed):
        print(f"{category:26}{ratio(hit[category], false_alarm[category]):>9}"
              f"{ratio(hit[category], missed[category]):>8}")
    print(f"{'TOTAL':26}{ratio(sum(hit.values()), sum(false_alarm.values())):>9}"
          f"{ratio(sum(hit.values()), sum(missed.values())):>8}")
    print(f"cost estimat: {usage.cost_usd:.4f} USD")


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1))
