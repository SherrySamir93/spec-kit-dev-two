"""DeepEval automated evaluation suite.

Run with: python tests/evaluation/deepeval_suite.py
Requires OPENAI_API_KEY in environment or .env file.
Results written to tests/evaluation/results.json (overwritten each run).
"""

import json
from datetime import datetime
from pathlib import Path

from rich.console import Console

from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.evaluation.deepeval_runner import DeepEvalRunner
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient

RESULTS_PATH = Path(__file__).parent / "results.json"

QA_PAIRS = [
    # Mathematics (2)
    {"question": "What is the Pythagorean theorem?",
     "expected_answer": "right triangle sides squares hypotenuse"},
    {"question": "How do you calculate the area of a circle?",
     "expected_answer": "pi radius squared area"},
    # Science (2)
    {"question": "What is photosynthesis?",
     "expected_answer": "plants sunlight carbon dioxide oxygen glucose"},
    {"question": "What causes a solar eclipse?",
     "expected_answer": "moon blocks sun shadow earth"},
    # History (2)
    {"question": "When did the First World War end?",
     "expected_answer": "1918 armistice November war ended"},
    {"question": "Who was the first President of the United States?",
     "expected_answer": "George Washington first president"},
    # Literature (2)
    {"question": "What is the main theme of Romeo and Juliet?",
     "expected_answer": "love tragedy family feud conflict"},
    {"question": "Who wrote the novel 1984?",
     "expected_answer": "George Orwell dystopian totalitarian"},
    # Geography (2)
    {"question": "What is the longest river in the world?",
     "expected_answer": "Nile river Africa longest"},
    {"question": "On which continent is the Sahara Desert located?",
     "expected_answer": "Africa desert largest hot"},
]


def run_evaluation() -> None:
    """Run the full evaluation suite and persist results to results.json."""
    settings = Settings()
    client = OpenAIClient(settings)
    runner = DeepEvalRunner(client)
    console = Console()

    console.print("Building test cases...")
    test_cases = runner.build_test_cases(QA_PAIRS)

    console.print("Scoring with AnswerRelevancyMetric...")
    results = runner.run_suite(test_cases)

    passed_count = sum(r.passed for r in results)
    scored = [r for r in results if r.score is not None]
    avg_score = sum(r.score for r in scored) / len(scored) if scored else 0.0

    output = {
        "run_at": datetime.utcnow().isoformat(),
        "total": len(results),
        "passed": passed_count,
        "pass_rate": passed_count / len(results),
        "results": [r.model_dump(mode="json") for r in results],
    }

    RESULTS_PATH.write_text(json.dumps(output, indent=2))
    console.print(f"Results saved to {RESULTS_PATH}")
    console.print(f"Average score: {avg_score:.3f} | {passed_count}/{len(results)} above threshold (0.7)")


if __name__ == "__main__":
    run_evaluation()
