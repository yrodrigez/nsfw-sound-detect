import numpy as np

from app.domain import AudioClip
from app.infrastructure._resample import resample_linear


class NumpyPcmStreamDecoder:
    def decode_chunk(
        self,
        data: bytes,
        *,
        source_sample_rate: int,
        target_sample_rate: int,
    ) -> AudioClip:
        if len(data) % 2:
            data = data[:-1]
        ints = np.frombuffer(data, dtype="<i2")
        floats = ints.astype(np.float32) / 32768.0
        resampled = resample_linear(floats, source_sample_rate, target_sample_rate)
        return AudioClip(
            samples=tuple(float(s) for s in resampled),
            sample_rate=target_sample_rate,
        )

    def resample_floats(
        self,
        samples: tuple[float, ...],
        *,
        source_sample_rate: int,
        target_sample_rate: int,
    ) -> AudioClip:
        arr = np.asarray(samples, dtype=np.float32)
        resampled = resample_linear(arr, source_sample_rate, target_sample_rate)
        return AudioClip(
            samples=tuple(float(s) for s in resampled),
            sample_rate=target_sample_rate,
        )
