from dataclasses import dataclass

from app.application.ports import AudioTaggerPort
from app.domain import AudioClip, TagPrediction


@dataclass(frozen=True)
class AnalyzeAudioUseCase:
    tagger: AudioTaggerPort
    score_threshold: float = 0.0
    top_k: int | None = None

    def execute(self, clip: AudioClip) -> list[TagPrediction]:
        predictions = self.tagger.tag(clip)
        kept = [p for p in predictions if p.score >= self.score_threshold]
        kept.sort(key=lambda p: p.score, reverse=True)
        if self.top_k is not None:
            kept = kept[: self.top_k]
        return kept
