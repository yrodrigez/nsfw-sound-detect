from app.application.streaming import StreamingAnalyzer, StreamingConfig, StreamingFrame
from app.application.use_cases import AnalyzeAudioUseCase
from app.domain import AudioClip, TagPrediction


class RecordingTagger:
    def __init__(self, score: float = 0.9) -> None:
        self._score = score
        self.calls: list[int] = []

    def tag(self, clip: AudioClip) -> list[TagPrediction]:
        self.calls.append(len(clip.samples))
        return [TagPrediction("/m/fart", "Fart", self._score)]


class FakePcmDecoder:
    """Application-layer fake: PCM16 LE -> floats, identity resample (no numpy)."""

    def decode_chunk(self, data: bytes, *, source_sample_rate: int, target_sample_rate: int) -> AudioClip:
        if len(data) % 2:
            data = data[:-1]
        samples = tuple(
            int.from_bytes(data[i : i + 2], "little", signed=True) / 32768.0
            for i in range(0, len(data), 2)
        )
        if source_sample_rate != target_sample_rate:
            ratio = target_sample_rate / source_sample_rate
            new_len = max(1, int(round(len(samples) * ratio)))
            samples = tuple(samples[min(int(i / ratio), len(samples) - 1)] for i in range(new_len))
        return AudioClip(samples=samples, sample_rate=target_sample_rate)

    def resample_floats(self, samples, *, source_sample_rate: int, target_sample_rate: int):
        if source_sample_rate == target_sample_rate:
            return AudioClip(samples=tuple(samples), sample_rate=target_sample_rate)
        ratio = target_sample_rate / source_sample_rate
        new_len = max(1, int(round(len(samples) * ratio)))
        out = tuple(samples[min(int(i / ratio), len(samples) - 1)] for i in range(new_len))
        return AudioClip(samples=out, sample_rate=target_sample_rate)


def _analyzer(tagger: RecordingTagger, *, window_ms=2000, hop_ms=1000, sample_rate=16000):
    use_case = AnalyzeAudioUseCase(tagger=tagger)
    config = StreamingConfig(sample_rate=sample_rate, window_ms=window_ms, hop_ms=hop_ms)
    return StreamingAnalyzer(use_case=use_case, config=config, pcm_decoder=FakePcmDecoder())


def test_feeds_partial_window_emit_nothing():
    tagger = RecordingTagger()
    analyzer = _analyzer(tagger)

    frames = analyzer.push(b"\x00\x00" * 16000)  # 1s of PCM16 @ 16kHz
    assert frames == []
    assert tagger.calls == []


def test_full_window_emits_one_frame_with_window_bounds():
    tagger = RecordingTagger()
    analyzer = _analyzer(tagger, window_ms=2000, hop_ms=2000)

    frames = analyzer.push(b"\x00\x00" * 32000)  # 2s PCM16 @ 16kHz

    assert len(frames) == 1
    frame = frames[0]
    assert isinstance(frame, StreamingFrame)
    assert frame.window_start_ms == 0
    assert frame.window_end_ms == 2000
    assert [p.description for p in frame.predictions] == ["Fart"]
    assert tagger.calls[0] >= 32000  # resampled to target SR


def test_sliding_hop_emits_multiple_frames():
    tagger = RecordingTagger()
    analyzer = _analyzer(tagger, window_ms=2000, hop_ms=1000)

    frames = analyzer.push(b"\x00\x00" * 48000)  # 3s @ 16kHz -> windows at [0..2], [1..3]

    assert len(frames) == 2
    assert frames[0].window_start_ms == 0
    assert frames[0].window_end_ms == 2000
    assert frames[1].window_start_ms == 1000
    assert frames[1].window_end_ms == 3000


def test_flush_with_empty_buffer_emits_nothing():
    tagger = RecordingTagger()
    analyzer = _analyzer(tagger, window_ms=2000, hop_ms=2000)
    assert analyzer.flush() == []


def test_flush_after_push_returns_final_tail():
    tagger = RecordingTagger()
    analyzer = _analyzer(tagger, window_ms=2000, hop_ms=2000)

    analyzer.push(b"\x00\x00" * 32000)  # window fires
    extra = analyzer.push(b"\x00\x00" * 16000)  # 1s leftover
    assert extra == []
    final = analyzer.flush()
    assert len(final) == 1
    assert final[0].is_final is True
