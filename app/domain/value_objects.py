from dataclasses import dataclass


@dataclass(frozen=True)
class AudioClip:
    samples: tuple[float, ...]
    sample_rate: int

    def __post_init__(self) -> None:
        if self.sample_rate <= 0:
            raise ValueError("sample_rate must be positive")


@dataclass(frozen=True)
class AudioTag:
    mid: str
    description: str


@dataclass(frozen=True)
class TagPrediction:
    mid: str
    description: str
    score: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.score <= 1.0:
            raise ValueError(f"score must be in [0, 1], got {self.score}")
