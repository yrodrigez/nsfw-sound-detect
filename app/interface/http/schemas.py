from pydantic import BaseModel


class AudioPayload(BaseModel):
    content: str | None = None


class AnalyzeRequest(BaseModel):
    audio: AudioPayload
