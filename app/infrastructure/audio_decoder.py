import io

import numpy as np
import soundfile as sf

from app.domain import AudioClip
from app.infrastructure._resample import resample_linear


class SoundfileAudioDecoder:
    def __init__(self, target_sample_rate: int = 32000) -> None:
        self._target_sr = target_sample_rate

    def decode(self, data: bytes) -> AudioClip:
        try:
            samples, sr = sf.read(io.BytesIO(data), dtype="float32", always_2d=False)
        except (sf.SoundFileError, RuntimeError, ValueError) as exc:
            raise ValueError(f"undecodable audio: {exc}") from exc

        mono = _to_mono(samples)
        resampled = resample_linear(mono, sr, self._target_sr)
        return AudioClip(samples=tuple(float(s) for s in resampled), sample_rate=self._target_sr)


def _to_mono(samples: np.ndarray) -> np.ndarray:
    if samples.ndim == 1:
        return samples.astype(np.float32, copy=False)
    return samples.mean(axis=1).astype(np.float32, copy=False)
