import io

import numpy as np
import soundfile as sf

from app.infrastructure.audio_decoder import SoundfileAudioDecoder


def _wav_bytes(samples: np.ndarray, sample_rate: int) -> bytes:
    buf = io.BytesIO()
    sf.write(buf, samples, sample_rate, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def test_decodes_wav_to_target_sample_rate_mono_float32():
    duration = 1.0
    src_sr = 16000
    t = np.linspace(0, duration, int(src_sr * duration), endpoint=False)
    mono = 0.1 * np.sin(2 * np.pi * 440 * t).astype(np.float32)

    decoder = SoundfileAudioDecoder(target_sample_rate=32000)
    clip = decoder.decode(_wav_bytes(mono, src_sr))

    assert clip.sample_rate == 32000
    assert abs(len(clip.samples) - int(32000 * duration)) <= 2
    assert all(isinstance(s, float) for s in clip.samples[:5])


def test_decodes_stereo_to_mono():
    src_sr = 32000
    samples = np.stack(
        [
            np.full(1000, 0.5, dtype=np.float32),
            np.full(1000, -0.5, dtype=np.float32),
        ],
        axis=1,
    )
    decoder = SoundfileAudioDecoder(target_sample_rate=32000)
    clip = decoder.decode(_wav_bytes(samples, src_sr))

    assert clip.sample_rate == 32000
    assert len(clip.samples) == 1000
    assert abs(clip.samples[0]) < 1e-3


def test_invalid_audio_raises_value_error():
    decoder = SoundfileAudioDecoder(target_sample_rate=32000)
    try:
        decoder.decode(b"not an audio file")
    except ValueError:
        return
    raise AssertionError("expected ValueError")
