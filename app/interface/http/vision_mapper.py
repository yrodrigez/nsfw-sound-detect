from typing import Any, Iterable

from app.domain import TagPrediction


def to_vision_response(
    predictions: Iterable[TagPrediction],
    *,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    response: dict[str, Any] = {
        "labelAnnotations": [
            {
                "mid": p.mid,
                "description": p.description,
                "score": p.score,
                "topicality": p.score,
            }
            for p in predictions
        ]
    }
    if extra:
        response.update(extra)
    return {"responses": [response]}
