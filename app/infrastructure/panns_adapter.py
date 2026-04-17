from typing import Protocol

import numpy as np

from app.domain import AudioClip, TagPrediction
from app.infrastructure.class_labels_repository import ClassLabelsRepository


class _PannsModel(Protocol):
    def inference(self, waveform: np.ndarray): ...


class PannsAudioTagger:
    def __init__(self, *, model: _PannsModel, labels: ClassLabelsRepository) -> None:
        self._model = model
        self._labels = labels

    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        waveform = np.asarray(clip.samples, dtype=np.float32)[None, :]
        clipwise, _ = self._model.inference(waveform)
        probs = np.clip(np.asarray(clipwise[0], dtype=np.float32), 0.0, 1.0)

        predictions: list[TagPrediction] = []
        for idx, score in enumerate(probs):
            try:
                mid, description = self._labels.get(idx)
            except KeyError:
                continue
            predictions.append(TagPrediction(mid=mid, description=description, score=float(score)))
        return predictions
