from enum import Enum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from pytest import mark

from type_operators.codegen.main import generate_types
from type_operators.types import TType


class IntEnum(int, Enum):
    enum_key = 42


class StrEnum(str, Enum):
    enum_key = "some value"


@mark.parametrize("unpack_enum_values", [False, True])
def test_generate_types(tmp_path, snapshot, unpack_enum_values):
    output_path = Path(tmp_path / "generated.py")

    class ModelToRename(BaseModel):
        prop: str

    class SampleModel(BaseModel):
        required_field: str = Field(..., description="Sample description")
        nullable_field: int | None = Field(...)
        optional_field: bool | None = Field(None)
        optional: str | None = None

        literal: Literal["fixed value"]
        literal_optional: Literal["default value"] = "default value"
        literal_int_enum: Literal[IntEnum.enum_key]
        literal_int_enum_optional: Literal[IntEnum.enum_key] = IntEnum.enum_key
        literal_str_enum: Literal[StrEnum.enum_key]
        literal_str_enum_optional: Literal[StrEnum.enum_key] = StrEnum.enum_key

        int_enum: IntEnum
        str_enum: StrEnum

        model: ModelToRename

    models: dict[str, type[BaseModel]] = {
        "RenamedModel": ModelToRename,
        "SampleModelName": SampleModel,
    }

    non_model_types: dict[str, TType] = {"SampleType": str | int}

    remap = {"ModelToRename": "RemappedModel"}

    generate_types(
        output_path=output_path,
        models=models,
        non_model_types=non_model_types,
        remap=remap,
        unpack_enum_values=unpack_enum_values,
    )

    assert output_path.exists()
    assert output_path.read_text() == snapshot
