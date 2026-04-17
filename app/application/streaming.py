from dataclasses import dataclass, field, replace

from app.application.ports import PcmStreamDecoderPort
from app.application.use_cases import AnalyzeAudioUseCase
from app.domain import TagPrediction


@dataclass(frozen=True)
class StreamingConfig:
    sample_rate: int = 16000
    window_ms: int = 2000
    hop_ms: int = 250
    target_sample_rate: int = 32000

    @property
    def window_samples(self) -> int:
        return int(self.sample_rate * self.window_ms / 1000)

    @property
    def hop_samples(self) -> int:
        return int(self.sample_rate * self.hop_ms / 1000)


@dataclass(frozen=True)
class StreamingFrame:
    window_start_ms: int
    window_end_ms: int
    predictions: list[TagPrediction]
    is_final: bool = False


@dataclass
class StreamingAnalyzer:
    use_case: AnalyzeAudioUseCase
    config: StreamingConfig
    pcm_decoder: PcmStreamDecoderPort
    _buffer: tuple[float, ...] = field(default_factory=tuple, init=False)
    _samples_consumed: int = field(default=0, init=False)

    def push(self, pcm16_le: bytes) -> list[StreamingFrame]:
        if not pcm16_le:
            return []
        source_clip = self.pcm_decoder.decode_chunk(
            pcm16_le,
            source_sample_rate=self.config.sample_rate,
            target_sample_rate=self.config.sample_rate,
        )
        self._buffer = self._buffer + source_clip.samples
        return self._drain()

    def flush(self) -> list[StreamingFrame]:
        if not self._buffer:
            return []
        window = self.config.window_samples
        samples = self._buffer
        if len(samples) < window:
            samples = samples + (0.0,) * (window - len(samples))
        frame = self._infer(samples)
        self._buffer = ()
        return [replace(frame, is_final=True)]

    def _drain(self) -> list[StreamingFrame]:
        frames: list[StreamingFrame] = []
        window = self.config.window_samples
        hop = self.config.hop_samples
        while len(self._buffer) >= window:
            frames.append(self._infer(self._buffer[:window]))
            self._buffer = self._buffer[hop:]
            self._samples_consumed += hop
        return frames

    def _infer(self, window_samples: tuple[float, ...]) -> StreamingFrame:
        clip = self.pcm_decoder.resample_floats(
            window_samples,
            source_sample_rate=self.config.sample_rate,
            target_sample_rate=self.config.target_sample_rate,
        )
        start_ms = self._samples_consumed * 1000 // self.config.sample_rate
        end_ms = start_ms + self.config.window_ms
        predictions = self.use_case.execute(clip)
        return StreamingFrame(start_ms, end_ms, predictions)
