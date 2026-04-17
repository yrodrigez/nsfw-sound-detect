import base64
import io

import pytest
from fastapi.testclient import TestClient

from app.application.use_cases import AnalyzeAudioUseCase
from app.domain import AudioClip, TagPrediction
from app.interface.http.app_factory import build_app


class FakeTagger:
    def __init__(self, predictions: list[TagPrediction]) -> None:
        self._predictions = predictions

    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        return list(self._predictions)


class FakeDecoder:
    def __init__(self, clip: AudioClip | None = None, raise_exc: Exception | None = None) -> None:
        self._clip = clip or AudioClip(samples=(0.0,), sample_rate=32000)
        self._raise = raise_exc
        self.received: bytes | None = None

    def decode(self, data: bytes) -> AudioClip:
        self.received = data
        if self._raise is not None:
            raise self._raise
        return self._clip


def _client(tagger: FakeTagger, decoder: FakeDecoder, max_bytes: int = 25 * 1024 * 1024) -> TestClient:
    app = build_app(
        use_case=AnalyzeAudioUseCase(tagger=tagger),
        decoder=decoder,
        max_request_bytes=max_bytes,
    )
    return TestClient(app)


def test_analyze_json_base64_returns_google_vision_shape():
    tagger = FakeTagger([
        TagPrediction("/m/fart", "Fart", 0.91),
        TagPrediction("/m/09x0r", "Speech", 0.12),
    ])
    decoder = FakeDecoder()
    client = _client(tagger, decoder)

    payload_bytes = b"\x00\x01\x02"
    body = {"audio": {"content": base64.b64encode(payload_bytes).decode("ascii")}}

    response = client.post("/v1/audio:analyze", json=body)

    assert response.status_code == 200
    assert decoder.received == payload_bytes
    data = response.json()
    assert data == {
        "responses": [
            {
                "labelAnnotations": [
                    {"mid": "/m/fart", "description": "Fart", "score": 0.91, "topicality": 0.91},
                    {"mid": "/m/09x0r", "description": "Speech", "score": 0.12, "topicality": 0.12},
                ]
            }
        ]
    }


def test_analyze_multipart_file_upload_returns_same_shape():
    tagger = FakeTagger([TagPrediction("/m/fart", "Fart", 0.5)])
    decoder = FakeDecoder()
    client = _client(tagger, decoder)

    files = {"file": ("clip.wav", io.BytesIO(b"RIFFxxx"), "audio/wav")}
    response = client.post("/v1/audio:analyze", files=files)

    assert response.status_code == 200
    data = response.json()
    assert data["responses"][0]["labelAnnotations"][0]["description"] == "Fart"


def test_analyze_empty_predictions_returns_empty_label_annotations():
    client = _client(FakeTagger([]), FakeDecoder())
    body = {"audio": {"content": base64.b64encode(b"x").decode("ascii")}}

    response = client.post("/v1/audio:analyze", json=body)

    assert response.status_code == 200
    assert response.json() == {"responses": [{"labelAnnotations": []}]}


def test_analyze_missing_payload_returns_400():
    client = _client(FakeTagger([]), FakeDecoder())
    response = client.post("/v1/audio:analyze", json={"audio": {}})
    assert response.status_code == 400


def test_analyze_invalid_base64_returns_400():
    client = _client(FakeTagger([]), FakeDecoder())
    response = client.post("/v1/audio:analyze", json={"audio": {"content": "!!!not-b64!!!"}})
    assert response.status_code == 400


def test_analyze_undecodable_audio_returns_400():
    decoder = FakeDecoder(raise_exc=ValueError("bad header"))
    client = _client(FakeTagger([]), decoder)
    body = {"audio": {"content": base64.b64encode(b"garbage").decode("ascii")}}
    response = client.post("/v1/audio:analyze", json=body)
    assert response.status_code == 400


def test_analyze_oversize_payload_returns_413():
    client = _client(FakeTagger([]), FakeDecoder(), max_bytes=16)
    big = base64.b64encode(b"x" * 64).decode("ascii")
    response = client.post("/v1/audio:analyze", json={"audio": {"content": big}})
    assert response.status_code == 413


def test_analyze_oversize_multipart_returns_413():
    client = _client(FakeTagger([]), FakeDecoder(), max_bytes=16)
    files = {"file": ("big.wav", io.BytesIO(b"x" * 128), "audio/wav")}
    response = client.post("/v1/audio:analyze", files=files)
    assert response.status_code == 413
