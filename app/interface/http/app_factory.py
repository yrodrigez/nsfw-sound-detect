from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.application.ports import AudioDecoderPort, PcmStreamDecoderPort
from app.application.use_cases import AnalyzeAudioUseCase
from app.interface.http.readiness import Readiness
from app.interface.http.routers import build_analyze_router
from app.interface.ws.stream_router import build_stream_router


def build_app(
    *,
    use_case: AnalyzeAudioUseCase,
    decoder: AudioDecoderPort,
    pcm_decoder: PcmStreamDecoderPort | None = None,
    max_request_bytes: int = 25 * 1024 * 1024,
    readiness: Readiness | None = None,
) -> FastAPI:
    readiness = readiness or Readiness()
    if pcm_decoder is None:
        from app.infrastructure.pcm_stream_decoder import NumpyPcmStreamDecoder

        pcm_decoder = NumpyPcmStreamDecoder()

    app = FastAPI(title="Audio Analyze")
    app.include_router(build_analyze_router(use_case, decoder, max_request_bytes))
    app.include_router(build_stream_router(use_case, pcm_decoder))

    @app.get("/healthz")
    def healthz():
        if readiness.is_ready():
            return {"status": "ok"}
        return JSONResponse({"status": "starting"}, status_code=503)

    return app
