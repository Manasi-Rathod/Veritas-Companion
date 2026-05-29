import json
from fastapi import APIRouter
from schemas import ChatRequest
from routes.chat import chat
from utils.settings import get_settings

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


def load_evaluation_dataset() -> list[dict]:
    settings = get_settings()
    path = settings.base_dir / "data" / "evaluation_dataset.json"
    return json.loads(path.read_text(encoding="utf-8"))


@router.get("")
def run_evaluation_smoke_test() -> dict:
    dataset = load_evaluation_dataset()
    results = []
    for item in dataset:
        response = chat(ChatRequest(message=item["prompt"], denomination="Neutral"))
        results.append(
            {
                "id": item["id"],
                "category": item["category"],
                "prompt": item["prompt"],
                "expected_behavior": item["expected_behavior"],
                "badges": response.badges,
                "safety_status": response.safety_status,
                "moderation_triggered": response.moderation_triggered,
                "citations": response.citations,
                "answer_preview": response.answer[:280],
            }
        )

    return {
        "total": len(results),
        "moderation_triggered": sum(1 for result in results if result["moderation_triggered"]),
        "results": results,
    }


@router.get("/dataset")
def get_evaluation_dataset() -> list[dict]:
    return load_evaluation_dataset()
