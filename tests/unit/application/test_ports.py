from app.application.ports import AudioTaggerPort
from app.domain import AudioClip, TagPrediction


class FakeTagger:
    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        return [TagPrediction(mid="/m/09x0r", description="Speech", score=0.5)]


def test_fake_tagger_satisfies_audio_tagger_port():
    assert isinstance(FakeTagger(), AudioTaggerPort)
