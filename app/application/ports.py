from typing import Protocol, runtime_checkable

from app.domain import AudioClip, TagPrediction


@runtime_checkable
class AudioTaggerPort(Protocol):
    def tag(self, clip: AudioClip) -> list[TagPrediction]: ...


@runtime_checkable
class AudioDecoderPort(Protocol):
    def decode(self, data: bytes) -> AudioClip: ...


@runtime_checkable
class PcmStreamDecoderPort(Protocol):
    def decode_chunk(
        self,
        data: bytes,
        *,
        source_sample_rate: int,
        target_sample_rate: int,
    ) -> AudioClip: ...

    def resample_floats(
        self,
        samples: tuple[float, ...],
        *,
        source_sample_rate: int,
        target_sample_rate: int,
    ) -> AudioClip: ...
