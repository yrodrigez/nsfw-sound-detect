import asyncio
import os
from pathlib import Path

from app.application.use_cases import AnalyzeAudioUseCase
from app.infrastructure.audio_decoder import SoundfileAudioDecoder
from app.infrastructure.class_labels_repository import ClassLabelsRepository
from app.infrastructure.panns_adapter import PannsAudioTagger
from app.infrastructure.pcm_stream_decoder import NumpyPcmStreamDecoder
from app.interface.http.app_factory import build_app
from app.interface.http.readiness import Readiness


def _labels_path() -> Path:
    env = os.environ.get("PANNS_LABELS_PATH")
    if env:
        return Path(env)
    return Path.home() / "panns_data" / "class_labels_indices.csv"


def _max_request_bytes() -> int:
    return int(os.environ.get("AUDIO_MAX_BYTES", 25 * 1024 * 1024))


def _score_threshold() -> float:
    return float(os.environ.get("AUDIO_SCORE_THRESHOLD", 0.05))


def _top_k() -> int | None:
    raw = os.environ.get("AUDIO_TOP_K")
    return int(raw) if raw else 10


def create_app():
    labels = ClassLabelsRepository.from_csv(_labels_path())
    readiness = Readiness()

    # Model load is expensive; defer to startup event so healthz reflects state.
    from panns_inference import AudioTagging  # local import: keeps test imports cheap

    tagger_holder: dict[str, PannsAudioTagger] = {}

    async def load_model() -> None:
        model = await asyncio.to_thread(AudioTagging, checkpoint_path=None, device="cpu")
        tagger_holder["t"] = PannsAudioTagger(model=model, labels=labels)
        readiness.mark_ready()

    class LazyTagger:
        def tag(self, clip):
            return tagger_holder["t"].tag(clip)

    use_case = AnalyzeAudioUseCase(
        tagger=LazyTagger(),
        score_threshold=_score_threshold(),
        top_k=_top_k(),
    )
    decoder = SoundfileAudioDecoder(target_sample_rate=32000)

    app = build_app(
        use_case=use_case,
        decoder=decoder,
        pcm_decoder=NumpyPcmStreamDecoder(),
        max_request_bytes=_max_request_bytes(),
        readiness=readiness,
    )

    @app.on_event("startup")
    async def _startup() -> None:
        await load_model()

    return app


app = create_app()
