import json
from pathlib import Path
from statistics import mean

from langfuse import Langfuse

from app.core.config import settings
from app.schemas.receipt import ReceiptExtraction
from app.services.llm_service import extract_receipt
from app.services.judge_service import evaluate_receipt


langfuse = Langfuse(
    public_key=settings.LANGFUSE_PUBLIC_KEY,
    secret_key=settings.LANGFUSE_SECRET_KEY,
    base_url=settings.LANGFUSE_HOST,
)

DATASET_PATH = Path(__file__).parent / "golden_dataset.json"


def run_evaluation():

    dataset = json.loads(
        DATASET_PATH.read_text(encoding="utf-8")
    )

    scores = []

    try:
        for example in dataset:

            print(f"\nEvaluation : {example['id']}")

            ocr_text = example["ocr_text"]

            expected = ReceiptExtraction.model_validate(
                example["expected"]
            )

            with langfuse.start_as_current_observation(
                name="receipt-evaluation",
                as_type="span",
                input=ocr_text,
                metadata={"dataset_id": example["id"]},
            ) as trace:

                # Extraction avec Llama.
                with langfuse.start_as_current_observation(
                    name="receipt-extraction",
                    as_type="generation",
                    model=settings.OLLAMA_MODEL,
                    input=ocr_text,
                ) as generation:

                    actual = extract_receipt(ocr_text)

                    generation.update(
                        output=actual.model_dump(mode="json")
                    )

                # Evaluation avec DeepSeek.
                with langfuse.start_as_current_observation(
                    name="llm-as-a-judge",
                    as_type="generation",
                    model=settings.OLLAMA_JUDGE_MODEL,
                    input={
                        "ocr_text": ocr_text,
                        "expected": expected.model_dump(mode="json"),
                        "actual": actual.model_dump(mode="json"),
                    },
                ) as judge:

                    result = evaluate_receipt(
                        ocr_text,
                        expected,
                        actual,
                    )

                    judge.update(
                        output=result.model_dump(mode="json")
                    )

                metrics = {
                    "accuracy": result.accuracy,
                    "completeness": result.completeness,
                    "faithfulness": result.faithfulness,
                    "overall_score": result.overall_score,
                }

                for name, value in metrics.items():

                    langfuse.score_current_trace(
                        name=name,
                        value=float(value),
                        data_type="NUMERIC",
                        comment=result.justification,
                    )

                trace.update(output=metrics)

                scores.append(float(result.overall_score))

                print(result.model_dump_json(indent=2))
                print("Score global :", result.overall_score)

        if scores:
            print("\n--- RESULTATS ---")
            print("Tickets évalués :", len(scores))
            print("Score moyen :", round(mean(scores), 2))

    finally:
        langfuse.flush()


if __name__ == "__main__":
    run_evaluation()