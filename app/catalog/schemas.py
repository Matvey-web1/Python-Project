from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Size = Literal["ONE SIZE", "XS", "S", "M", "L", "XL"]


class ProductData(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=80)
    price: int = Field(gt=0, le=1000000)
    color: str = Field(min_length=1, max_length=40)
    category: Literal["Одежда", "Головные уборы", "Очки"]
    description: str = Field(min_length=1, max_length=600)
    image: str = Field(pattern=r"^p[0-8]$")
    sizes: dict[Size, Annotated[int, Field(ge=0, le=10000)]] = Field(min_length=1)
    active: bool = True


class Edit(ProductData):
    version: int = Field(gt=0)


class ProductOut(Edit):
    id: int
