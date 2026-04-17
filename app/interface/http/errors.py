from fastapi import HTTPException


class InvalidAudioRequest(HTTPException):
    def __init__(self, message: str) -> None:
        super().__init__(status_code=400, detail={"error": {"code": 400, "message": message}})


class PayloadTooLarge(HTTPException):
    def __init__(self, limit: int) -> None:
        super().__init__(
            status_code=413,
            detail={"error": {"code": 413, "message": f"payload exceeds {limit} bytes"}},
        )
