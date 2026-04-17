import subprocess
import sys


def test_application_layer_does_not_import_heavy_frameworks():
    code = (
        "import sys, "
        "app.application.ports, app.application.use_cases, app.application.streaming;"
        "bad = [m for m in ('torch','fastapi','librosa','panns_inference','soundfile','numpy')"
        " if m in sys.modules];"
        "assert not bad, bad"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
