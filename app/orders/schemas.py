from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.catalog.schemas import Size


class Line(BaseModel):
    model_config = ConfigDict(extra="forbid")
    product_id: int = Field(gt=0)
    size: Size
    quantity: int = Field(ge=1, le=20)


class Checkout(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    items: list[Line] = Field(min_length=1, max_length=50)

    @model_validator(mode="after")
    def unique_lines(self):
        if len({(i.product_id, i.size) for i in self.items}) != len(self.items):
            raise ValueError("Объедините одинаковые позиции")
        return self


class LineOut(Line):
    name: str
    price: int
    image: str


class OrderOut(BaseModel):
    id: int
    user_id: int
    total: int
    created_at: datetime
    status: str
    items: list[LineOut]
    confirmation: str | None


class Status(BaseModel):
    status: Literal["ready", "completed", "cancelled"]
