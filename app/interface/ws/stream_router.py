import json
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.application.ports import PcmStreamDecoderPort
from app.application.streaming import StreamingAnalyzer, StreamingConfig, StreamingFrame
from app.application.use_cases import AnalyzeAudioUseCase
from app.interface.http.vision_mapper import to_vision_response

_UNSUPPORTED_DATA = 1003


def build_stream_router(
    use_case: AnalyzeAudioUseCase,
    pcm_decoder: PcmStreamDecoderPort,
) -> APIRouter:
    router = APIRouter()

    @router.websocket("/v1/audio:stream")
    async def stream(ws: WebSocket) -> None:
        await ws.accept()
        config = await _read_config(ws)
        if config is None:
            await ws.close(code=_UNSUPPORTED_DATA)
            return

        analyzer = StreamingAnalyzer(use_case=use_case, config=config, pcm_decoder=pcm_decoder)
        await ws.send_json({"ready": True})

        try:
            while True:
                message = await ws.receive()
                if message.get("type") == "websocket.disconnect":
                    return
                if message.get("bytes") is not None:
                    for frame in analyzer.push(message["bytes"]):
                        await ws.send_json(_frame_to_json(frame))
                elif message.get("text") is not None and _is_end_message(message["text"]):
                    for frame in analyzer.flush():
                        await ws.send_json(_frame_to_json(frame))
                    await ws.close()
                    return
        except WebSocketDisconnect:
            return

    return router


async def _read_config(ws: WebSocket) -> StreamingConfig | None:
    try:
        raw = await ws.receive_json()
    except Exception:
        return None
    try:
        return StreamingConfig(
            sample_rate=int(raw["sampleRate"]),
            window_ms=int(raw.get("windowMs", 2000)),
            hop_ms=int(raw.get("hopMs", 250)),
        )
    except (KeyError, TypeError, ValueError):
        return None


def _is_end_message(text: str) -> bool:
    try:
        data = json.loads(text)
    except ValueError:
        return False
    return isinstance(data, dict) and data.get("type") == "end"


def _frame_to_json(frame: StreamingFrame) -> dict[str, Any]:
    extra: dict[str, Any] = {
        "windowStartMs": frame.window_start_ms,
        "windowEndMs": frame.window_end_ms,
    }
    if frame.is_final:
        extra["isFinal"] = True
    return to_vision_response(frame.predictions, extra=extra)
