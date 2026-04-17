import numpy as np

from app.application.ports import AudioTaggerPort
from app.domain import AudioClip
from app.infrastructure.class_labels_repository import ClassLabelsRepository
from app.infrastructure.panns_adapter import PannsAudioTagger


class FakePannsModel:
    """Shape-compatible stand-in for panns_inference.AudioTagging."""

    def __init__(self, clipwise: np.ndarray) -> None:
        self._clipwise = clipwise
        self.received_shape: tuple[int, ...] | None = None

    def inference(self, waveform: np.ndarray):
        self.received_shape = waveform.shape
        embedding = np.zeros((1, 8), dtype=np.float32)
        return self._clipwise, embedding


def _repo() -> ClassLabelsRepository:
    return ClassLabelsRepository(
        {
            0: ("/m/09x0r", "Speech"),
            1: ("/m/05zppz", "Male speech"),
            2: ("/m/fart", "Fart"),
        }
    )


def test_adapter_satisfies_audio_tagger_port():
    model = FakePannsModel(np.zeros((1, 3), dtype=np.float32))
    adapter = PannsAudioTagger(model=model, labels=_repo())
    assert isinstance(adapter, AudioTaggerPort)


def test_adapter_maps_clipwise_output_to_tag_predictions():
    clipwise = np.array([[0.12, 0.01, 0.91]], dtype=np.float32)
    model = FakePannsModel(clipwise)
    adapter = PannsAudioTagger(model=model, labels=_repo())

    clip = AudioClip(samples=tuple([0.0] * 320), sample_rate=32000)
    predictions = adapter.tag(clip)

    by_description = {p.description: p for p in predictions}
    assert by_description["Speech"].mid == "/m/09x0r"
    assert by_description["Speech"].score == float(np.float32(0.12))
    assert by_description["Fart"].score == float(np.float32(0.91))
    assert model.received_shape == (1, 320)


def test_adapter_clamps_scores_to_valid_range():
    clipwise = np.array([[1.2, -0.3, 0.5]], dtype=np.float32)
    model = FakePannsModel(clipwise)
    adapter = PannsAudioTagger(model=model, labels=_repo())

    predictions = adapter.tag(AudioClip(samples=(0.0,), sample_rate=32000))
    scores = [p.score for p in predictions]
    assert max(scores) <= 1.0
    assert min(scores) >= 0.0
