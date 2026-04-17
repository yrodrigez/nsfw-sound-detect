from app.domain import TagPrediction
from app.interface.http.vision_mapper import to_vision_response


def test_empty_predictions_yield_empty_label_annotations():
    assert to_vision_response([]) == {"responses": [{"labelAnnotations": []}]}


def test_predictions_map_to_google_vision_shape_with_topicality_equal_to_score():
    predictions = [
        TagPrediction(mid="/m/09x0r", description="Speech", score=0.9),
        TagPrediction(mid="/m/fart", description="Fart", score=0.5),
    ]
    result = to_vision_response(predictions)
    assert result == {
        "responses": [
            {
                "labelAnnotations": [
                    {"mid": "/m/09x0r", "description": "Speech", "score": 0.9, "topicality": 0.9},
                    {"mid": "/m/fart", "description": "Fart", "score": 0.5, "topicality": 0.5},
                ]
            }
        ]
    }


def test_extra_fields_supported_for_streaming_frames():
    result = to_vision_response([], extra={"windowStartMs": 0, "windowEndMs": 2000})
    assert result == {
        "responses": [
            {
                "labelAnnotations": [],
                "windowStartMs": 0,
                "windowEndMs": 2000,
            }
        ]
    }
