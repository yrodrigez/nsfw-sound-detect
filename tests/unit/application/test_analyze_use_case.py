from app.application.ports import AudioTaggerPort
from app.application.use_cases import AnalyzeAudioUseCase
from app.domain import AudioClip, TagPrediction


class StubTagger:
    def __init__(self, predictions: list[TagPrediction]) -> None:
        self._predictions = predictions
        self.calls: list[AudioClip] = []

    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        self.calls.append(clip)
        return list(self._predictions)


def _clip() -> AudioClip:
    return AudioClip(samples=(0.0, 0.1), sample_rate=32000)


def test_use_case_returns_predictions_sorted_descending():
    tagger = StubTagger([
        TagPrediction("/m/a", "A", 0.10),
        TagPrediction("/m/b", "B", 0.80),
        TagPrediction("/m/c", "C", 0.40),
    ])
    use_case = AnalyzeAudioUseCase(tagger=tagger)

    result = use_case.execute(_clip())

    assert [p.description for p in result] == ["B", "C", "A"]
    assert tagger.calls, "tagger must be invoked"


def test_use_case_applies_score_threshold():
    tagger = StubTagger([
        TagPrediction("/m/a", "A", 0.10),
        TagPrediction("/m/b", "B", 0.80),
    ])
    use_case = AnalyzeAudioUseCase(tagger=tagger, score_threshold=0.5)

    result = use_case.execute(_clip())

    assert [p.description for p in result] == ["B"]


def test_use_case_applies_top_k():
    tagger = StubTagger([
        TagPrediction("/m/a", "A", 0.9),
        TagPrediction("/m/b", "B", 0.8),
        TagPrediction("/m/c", "C", 0.7),
    ])
    use_case = AnalyzeAudioUseCase(tagger=tagger, top_k=2)

    result = use_case.execute(_clip())

    assert [p.description for p in result] == ["A", "B"]


def test_use_case_empty_predictions_returns_empty_list():
    use_case = AnalyzeAudioUseCase(tagger=StubTagger([]))
    assert use_case.execute(_clip()) == []
