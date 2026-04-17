import base64
import binascii

from fastapi import APIRouter, Request
from starlette.datastructures import UploadFile

from app.application.ports import AudioDecoderPort
from app.application.use_cases import AnalyzeAudioUseCase
from app.interface.http.errors import InvalidAudioRequest, PayloadTooLarge
from app.interface.http.schemas import AnalyzeRequest
from app.interface.http.vision_mapper import to_vision_response


def build_analyze_router(
    use_case: AnalyzeAudioUseCase,
    decoder: AudioDecoderPort,
    max_request_bytes: int,
) -> APIRouter:
    router = APIRouter()

    def _analyze(audio_bytes: bytes):
        if len(audio_bytes) > max_request_bytes:
            raise PayloadTooLarge(max_request_bytes)
        try:
            clip = decoder.decode(audio_bytes)
        except Exception as exc:
            raise InvalidAudioRequest(f"could not decode audio: {exc}") from exc
        predictions = use_case.execute(clip)
        return to_vision_response(predictions)

    @router.post("/v1/audio:analyze")
    async def analyze(request: Request):
        content_type = request.headers.get("content-type", "")
        if content_type.startswith("multipart/form-data"):
            form = await request.form()
            upload = form.get("file")
            if not isinstance(upload, UploadFile):
                raise InvalidAudioRequest("missing file part")
            audio_bytes = await upload.read()
            if not audio_bytes:
                raise InvalidAudioRequest("empty file")
            return _analyze(audio_bytes)

        try:
            payload = AnalyzeRequest.model_validate(await request.json())
        except Exception as exc:
            raise InvalidAudioRequest(f"invalid json: {exc}") from exc

        if not payload.audio.content:
            raise InvalidAudioRequest("audio.content required")
        try:
            audio_bytes = base64.b64decode(payload.audio.content, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise InvalidAudioRequest(f"invalid base64: {exc}") from exc
        return _analyze(audio_bytes)

    return router
