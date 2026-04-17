import subprocess
import sys

import pytest

from app.domain import AudioClip, AudioTag, TagPrediction


def test_audio_clip_holds_waveform_and_sample_rate():
    clip = AudioClip(samples=(0.0, 0.1, -0.2), sample_rate=32000)
    assert clip.samples == (0.0, 0.1, -0.2)
    assert clip.sample_rate == 32000


def test_audio_tag_identity_equality():
    a = AudioTag(mid="/m/09x0r", description="Speech")
    b = AudioTag(mid="/m/09x0r", description="Speech")
    assert a == b


def test_tag_prediction_equality_and_fields():
    p = TagPrediction(mid="/m/09x0r", description="Speech", score=0.42)
    q = TagPrediction(mid="/m/09x0r", description="Speech", score=0.42)
    assert p == q
    assert p.score == 0.42


@pytest.mark.parametrize("bad", [-0.01, 1.01, 2.0])
def test_tag_prediction_score_out_of_range_raises(bad):
    with pytest.raises(ValueError):
        TagPrediction(mid="/m/09x0r", description="Speech", score=bad)


def test_audio_clip_rejects_non_positive_sample_rate():
    with pytest.raises(ValueError):
        AudioClip(samples=(0.0,), sample_rate=0)


def test_domain_has_no_heavy_imports():
    code = (
        "import sys, app.domain;"
        "bad = [m for m in ('torch','librosa','fastapi','numpy','panns_inference')"
        " if m in sys.modules];"
        "assert not bad, bad"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
