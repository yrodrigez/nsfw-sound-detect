from fastapi.testclient import TestClient

from app.application.use_cases import AnalyzeAudioUseCase
from app.domain import AudioClip, TagPrediction
from app.interface.http.app_factory import build_app
from app.interface.http.readiness import Readiness


class NopTagger:
    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        return []


class NopDecoder:
    def decode(self, data: bytes) -> AudioClip:
        return AudioClip(samples=(0.0,), sample_rate=32000)


def _client(readiness: Readiness) -> TestClient:
    app = build_app(
        use_case=AnalyzeAudioUseCase(tagger=NopTagger()),
        decoder=NopDecoder(),
        readiness=readiness,
    )
    return TestClient(app)


def test_healthz_returns_503_until_ready():
    readiness = Readiness()
    client = _client(readiness)

    response = client.get("/healthz")
    assert response.status_code == 503
    assert response.json() == {"status": "starting"}


def test_healthz_returns_200_once_marked_ready():
    readiness = Readiness()
    readiness.mark_ready()
    client = _client(readiness)

    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
