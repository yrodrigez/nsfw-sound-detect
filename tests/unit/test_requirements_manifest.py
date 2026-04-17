from pathlib import Path


def _requirement_names() -> set[str]:
    requirements = Path(__file__).resolve().parents[2] / "requirements.txt"
    names: set[str] = set()

    for line in requirements.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        for separator in ("[", "=", "<", ">", "!", "~"):
            stripped = stripped.split(separator, 1)[0]

        names.add(stripped.strip().lower())

    return names


def test_panns_inference_requires_explicit_torch_runtime_dependency():
    requirement_names = _requirement_names()

    assert "panns-inference" in requirement_names
    assert (
        "panns-inference" not in requirement_names or "torch" in requirement_names
    ), "panns-inference imports torch at runtime, so torch must be declared explicitly"
