from pydantic import BaseModel


class MessageResponse(BaseModel):
    message: str


class PlatformConfigOut(BaseModel):
    key: str
    value: str
    decision_ref: str | None = None
    is_finalized: bool
    description: str | None = None

    model_config = {"from_attributes": True}


class PlatformConfigUpdate(BaseModel):
    value: str
    is_finalized: bool = False
