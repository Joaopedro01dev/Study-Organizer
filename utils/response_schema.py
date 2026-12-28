from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints


def converter_para_utc(data: datetime):
    if data.tzinfo is None:
        return data

    try:
        return data.astimezone(timezone.utc).replace(tzinfo=None)
    except OverflowError:
        raise ValueError("Data fora do intervalo permitido")


ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
RecordId = Annotated[int, Field(ge=1, le=2**63 - 1)]
UtcDatetime = Annotated[datetime, AfterValidator(converter_para_utc)]


class ResponseBase(BaseModel):
    def to_response_dict(self):
        return self.model_dump(mode="json")


class OrmBase(ResponseBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class GenericResponse(BaseModel):
    msg: str
