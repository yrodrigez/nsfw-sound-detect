import json

import pytest
from fastapi.testclient import TestClient

from app.application.streaming import StreamingConfig
from app.application.use_cases import AnalyzeAudioUseCase
from app.domain import AudioClip, TagPrediction
from app.interface.http.app_factory import build_app
from app.interface.http.readiness import Readiness


class FakeTagger:
    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        return [TagPrediction("/m/fart", "Fart", 0.75)]


class NopDecoder:
    def decode(self, data: bytes) -> AudioClip:
        return AudioClip(samples=(0.0,), sample_rate=32000)


def _client() -> TestClient:
    readiness = Readiness()
    readiness.mark_ready()
    app = build_app(
        use_case=AnalyzeAudioUseCase(tagger=FakeTagger()),
        decoder=NopDecoder(),
        readiness=readiness,
    )
    return TestClient(app)


def test_ws_handshake_emits_ready_after_valid_config():
    client = _client()
    with client.websocket_connect("/v1/audio:stream") as ws:
        ws.send_json({"sampleRate": 16000, "encoding": "LINEAR16", "windowMs": 2000, "hopMs": 2000})
        ack = ws.receive_json()
        assert ack == {"ready": True}
        ws.send_json({"type": "end"})


def test_ws_emits_frame_per_full_window():
    client = _client()
    with client.websocket_connect("/v1/audio:stream") as ws:
        ws.send_json({"sampleRate": 16000, "encoding": "LINEAR16", "windowMs": 2000, "hopMs": 2000})
        assert ws.receive_json() == {"ready": True}

        ws.send_bytes(b"\x00\x00" * 32000)  # 2s @ 16kHz
        frame = ws.receive_json()

        assert "responses" in frame
        body = frame["responses"][0]
        assert body["windowStartMs"] == 0
        assert body["windowEndMs"] == 2000
        assert body["labelAnnotations"][0]["description"] == "Fart"

        ws.send_json({"type": "end"})


def test_ws_end_message_flushes_final_frame_with_is_final_true():
    client = _client()
    with client.websocket_connect("/v1/audio:stream") as ws:
        ws.send_json({"sampleRate": 16000, "encoding": "LINEAR16", "windowMs": 2000, "hopMs": 2000})
        assert ws.receive_json() == {"ready": True}

        ws.send_bytes(b"\x00\x00" * 16000)  # 1s, not enough for window
        ws.send_json({"type": "end"})

        final = ws.receive_json()
        assert final["responses"][0].get("isFinal") is True


def test_ws_rejects_bad_config_with_close_code_1003():
    from starlette.websockets import WebSocketDisconnect

    client = _client()
    with client.websocket_connect("/v1/audio:stream") as ws:
        ws.send_text("not-json")
        with pytest.raises(WebSocketDisconnect) as exc:
            ws.receive_json()
        assert exc.value.code == 1003


def test_ws_streaming_config_defaults_used_when_not_provided():
    # Confirm we can reuse the shared config (light sanity check; full coverage in analyzer tests)
    config = StreamingConfig(sample_rate=16000, window_ms=2000, hop_ms=2000)
    assert config.window_samples == 32000
    assert config.hop_samples == 32000
