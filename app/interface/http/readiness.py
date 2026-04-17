class Readiness:
    def __init__(self) -> None:
        self._ready = False

    def mark_ready(self) -> None:
        self._ready = True

    def is_ready(self) -> bool:
        return self._ready
