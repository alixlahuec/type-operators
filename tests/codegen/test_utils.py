from enum import Enum

from pydantic import BaseModel, Field
from pytest import mark

from type_operators.codegen.utils import print_pydantic_field_default


class IntEnum(int, Enum):
    enum_key = 42


class StrEnum(str, Enum):
    enum_key = "some value"


@mark.parametrize(
    "default_value, expected_result",
    [
        (42, "42"),
        (3.14, "3.14"),
        ("some value", '"some value"'),
        (False, "False"),
        (True, "True"),
        (IntEnum.enum_key, "IntEnum.enum_key"),
        (StrEnum.enum_key, "StrEnum.enum_key"),
    ],
)
def test_print_pydantic_field_default(default_value, expected_result):
    assert print_pydantic_field_default(default_value) == expected_result


def test_print_pydantic_field_default_with_unset_pydantic_default():
    class SampleModel(BaseModel):
        prop: str = Field(...)

    prop_field = SampleModel.model_fields["prop"]
    assert print_pydantic_field_default(prop_field.default) == "..."


@mark.parametrize(
    "default_value, expected_result",
    [
        (StrEnum.enum_key, '"some value"'),
        (IntEnum.enum_key, "42"),
    ],
)
def test_print_pydantic_field_default_with_unpack_enum_values(
    default_value, expected_result
):
    assert (
        print_pydantic_field_default(default_value, unpack_enum_values=True)
        == expected_result
    )
