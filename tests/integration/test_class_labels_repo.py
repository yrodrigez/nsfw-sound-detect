from pathlib import Path

import pytest

from app.infrastructure.class_labels_repository import ClassLabelsRepository


@pytest.fixture
def labels_csv(tmp_path: Path) -> Path:
    path = tmp_path / "class_labels_indices.csv"
    path.write_text(
        "index,mid,display_name\n"
        "0,/m/09x0r,Speech\n"
        "1,/m/05zppz,Male speech\n"
        "60,/m/fart,Fart\n",
        encoding="utf-8",
    )
    return path


def test_get_returns_mid_and_display_name(labels_csv: Path):
    repo = ClassLabelsRepository.from_csv(labels_csv)
    assert repo.get(0) == ("/m/09x0r", "Speech")
    assert repo.get(60) == ("/m/fart", "Fart")


def test_get_unknown_index_raises(labels_csv: Path):
    repo = ClassLabelsRepository.from_csv(labels_csv)
    with pytest.raises(KeyError):
        repo.get(999)


def test_len_reflects_number_of_loaded_classes(labels_csv: Path):
    repo = ClassLabelsRepository.from_csv(labels_csv)
    assert len(repo) == 3
