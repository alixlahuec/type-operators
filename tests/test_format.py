from enum import Enum
from functools import partial
from typing import Annotated, Literal, Union
from unittest.mock import patch

from pydantic import BaseModel, Field, RootModel
from pytest import mark

from type_operators.format import (
    format_enum,
    format_literal,
    format_python_value,
    format_type,
)


class IntegerEnum(int, Enum):
    SOME_KEY = 42


class StringEnum(str, Enum):
    SOME_KEY = "SOME VALUE"


@mark.parametrize(
    "input_value, use_raw_value, expected_result",
    [
        (StringEnum.SOME_KEY, False, "StringEnum.SOME_KEY"),
        (StringEnum.SOME_KEY, True, '"SOME VALUE"'),
        (IntegerEnum.SOME_KEY, False, "IntegerEnum.SOME_KEY"),
        (IntegerEnum.SOME_KEY, True, "42"),
    ],
)
def test_format_enum(input_value, use_raw_value, expected_result):
    res = format_enum(input_value, as_alias=False, use_raw_value=use_raw_value)
    assert res == expected_result


@mark.parametrize(
    "input_value, use_raw_value, expected_result",
    [
        (StringEnum.SOME_KEY, False, "StringEnumSOMEKEY"),
        (StringEnum.SOME_KEY, True, "SOMEVALUE"),
        (IntegerEnum.SOME_KEY, False, "IntegerEnumSOMEKEY"),
        (IntegerEnum.SOME_KEY, True, "42"),
    ],
)
def test_format_enum_as_alias(input_value, use_raw_value, expected_result):
    res = format_enum(input_value, as_alias=True, use_raw_value=use_raw_value)
    assert res == expected_result


def test_format_literal():
    input_type = Literal[
        "some value", 41, False, StringEnum.SOME_KEY, IntegerEnum.SOME_KEY
    ]
    res = format_literal(input_type, as_alias=False, unpack_enum_values=False)  # type: ignore[arg-type]
    assert (
        res
        == 'Literal["some value", 41, False, StringEnum.SOME_KEY, IntegerEnum.SOME_KEY]'
    )


def test_format_literal_unpack_enum_values():
    input_type = Literal[
        "some value", 41, False, StringEnum.SOME_KEY, IntegerEnum.SOME_KEY
    ]
    res = format_literal(input_type, as_alias=False, unpack_enum_values=True)  # type: ignore[arg-type]
    assert res == 'Literal["some value", 41, False, "SOME VALUE", 42]'


def test_format_literal_as_alias():
    input_type = Literal[
        "some value", 41, False, StringEnum.SOME_KEY, IntegerEnum.SOME_KEY
    ]
    res = format_literal(input_type, as_alias=True, unpack_enum_values=False)  # type: ignore[arg-type]
    assert res == "LiteralSomeValueOr41OrFalseOrStringEnumSOMEKEYOrIntegerEnumSOMEKEY"


def test_format_literal_as_alias_unpack_enum_values():
    input_type = Literal[
        "some value", 41, False, StringEnum.SOME_KEY, IntegerEnum.SOME_KEY
    ]
    res = format_literal(input_type, as_alias=True, unpack_enum_values=True)  # type: ignore[arg-type]
    assert res == "LiteralSomeValueOr41OrFalseOrSOMEVALUEOr42"


@mark.parametrize("as_alias", [True, False])
@mark.parametrize("unpack_enum_values", [True, False])
def test_format_python_value_delegates_enums(as_alias, unpack_enum_values):
    val = StringEnum.SOME_KEY
    with patch(
        "type_operators.format.format_enum", return_value="mock value"
    ) as mock_format_enum:
        res = format_python_value(
            val, as_alias=as_alias, unpack_enum_values=unpack_enum_values
        )
        assert res == "mock value"
        mock_format_enum.assert_called_once_with(
            val, as_alias=as_alias, use_raw_value=unpack_enum_values
        )


@mark.parametrize(
    "input_value, expected_result",
    [
        ("some value", '"some value"'),
        (42, "42"),
        (3.14, "3.14"),
        (False, "False"),
        (None, "None"),
    ],
)
def test_format_python_value(input_value, expected_result):
    res = format_python_value(input_value, as_alias=False, unpack_enum_values=False)
    assert res == expected_result


@mark.parametrize(
    "input_value, expected_result",
    [
        ("some value", "SomeValue"),
        (42, "42"),
        (3.14, "314"),
        (False, "False"),
        (None, "None"),
    ],
)
def test_format_python_value_as_alias(input_value, expected_result):
    res = format_python_value(input_value, as_alias=True, unpack_enum_values=False)
    assert res == expected_result


@mark.parametrize(
    "input_type, expected_result",
    [
        (None, "None"),
        (int, "int"),
        (str, "str"),
        (bool, "bool"),
        (float, "float"),
        (list, "list"),
        (dict[str, int], "dict[str, int]"),
        (dict[str, int | float], "dict[str, float | int]"),
        (dict[StringEnum, dict], "dict[StringEnum, dict]"),
        (dict[str, StringEnum], "dict[str, StringEnum]"),
        (dict[str, Union[StringEnum, int]], "dict[str, int | StringEnum]"),
        (
            dict[str, Union[Literal[StringEnum.SOME_KEY], int]],
            'dict[str, int | Literal["SOME VALUE"]]',
        ),
        (list[dict], "list[dict]"),
        (list[int | float], "list[float | int]"),
        (list[StringEnum], "list[StringEnum]"),
        (list[StringEnum | int], "list[int | StringEnum]"),
        (Literal["my string"], 'Literal["my string"]'),
        (Literal[42], "Literal[42]"),
        (Literal[True], "Literal[True]"),
        (Literal["my string", 42, True], 'Literal["my string", 42, True]'),
        (Literal[StringEnum.SOME_KEY], 'Literal["SOME VALUE"]'),
        (StringEnum, "StringEnum"),
        (Union[str], "str"),
        (Union[int], "int"),
        (Union[bool], "bool"),
        (Union[str, int], "int | str"),
        (Union[StringEnum, int], "int | StringEnum"),
        (Union[Literal[StringEnum.SOME_KEY], int], 'int | Literal["SOME VALUE"]'),
        (Union[str, BaseModel], "BaseModel | str"),
        (Union[None, BaseModel, str], "BaseModel | str | None"),
        (
            tuple[StringEnum, float, IntegerEnum, Literal["some value"]],
            'tuple[StringEnum, float, IntegerEnum, Literal["some value"]]',
        ),
    ],
)
def test_format_type(input_type, expected_result):
    tformat = partial(format_type, as_alias=False)

    res = tformat(input_type)
    assert res == expected_result

    annotated_type = Annotated[input_type, Field()]  # type: ignore[valid-type]
    assert tformat(annotated_type) == expected_result  # type: ignore[arg-type]

    BareRootModel = RootModel[input_type]  # type: ignore[valid-type]
    assert tformat(BareRootModel) == expected_result


@mark.parametrize(
    "input_type, expected_result",
    [
        (None, "None"),
        (int, "Int"),
        (str, "Str"),
        (bool, "Bool"),
        (float, "Float"),
        (list, "List"),
        (dict[str, int], "DictStrInt"),
        (dict[str, int | float], "DictStrUnionFloatInt"),
        (dict[StringEnum, dict], "DictStringEnumDict"),
        (dict[str, StringEnum], "DictStrStringEnum"),
        (dict[str, Union[StringEnum, int]], "DictStrUnionIntStringEnum"),
        (
            dict[str, Union[Literal[StringEnum.SOME_KEY], int]],
            "DictStrUnionIntLiteralSOMEVALUE",
        ),
        (list[dict], "ListDict"),
        (list[int | float], "ListUnionFloatInt"),
        (list[StringEnum], "ListStringEnum"),
        (list[StringEnum | int], "ListUnionIntStringEnum"),
        (Literal["my string"], "LiteralMyString"),
        (Literal[42], "Literal42"),
        (Literal[True], "LiteralTrue"),
        (Literal["my string", 42, True], "LiteralMyStringOr42OrTrue"),
        (Literal[StringEnum.SOME_KEY], "LiteralSOMEVALUE"),
        (Literal[IntegerEnum.SOME_KEY], "Literal42"),
        (StringEnum, "StringEnum"),
        (Union[str], "Str"),
        (Union[int], "Int"),
        (Union[bool], "Bool"),
        (Union[str, int], "UnionIntStr"),
        (Union[StringEnum, int], "UnionIntStringEnum"),
        (Union[Literal[StringEnum.SOME_KEY], int], "UnionIntLiteralSOMEVALUE"),
        (Union[str, BaseModel], "UnionBaseModelStr"),
        (Union[None, BaseModel, str], "UnionBaseModelStrNone"),
        (
            tuple[StringEnum, float, IntegerEnum, Literal["some value"]],
            "TupleStringEnumFloatIntegerEnumLiteralSomeValue",
        ),
    ],
)
def test_format_type_as_alias(input_type, expected_result):
    tformat = partial(format_type, as_alias=True)

    res = tformat(input_type)
    assert res == expected_result

    annotated_type = Annotated[input_type, Field()]  # type: ignore[valid-type]
    assert tformat(annotated_type) == expected_result  # type: ignore[arg-type]

    BareRootModel = RootModel[input_type]  # type: ignore[valid-type]
    assert tformat(BareRootModel) == f"RootModel{expected_result}"


@mark.parametrize(
    "input_type, as_alias, expected_result",
    [
        (Literal[StringEnum.SOME_KEY], True, "LiteralStringEnumSOMEKEY"),
        (Literal[StringEnum.SOME_KEY], False, "Literal[StringEnum.SOME_KEY]"),
        (Literal[IntegerEnum.SOME_KEY], True, "LiteralIntegerEnumSOMEKEY"),
        (Literal[IntegerEnum.SOME_KEY], False, "Literal[IntegerEnum.SOME_KEY]"),
    ],
)
def test_format_type_with_enum_values_preserved(input_type, as_alias, expected_result):
    tformat = partial(format_type, as_alias=as_alias, unpack_enum_values=False)
    res = tformat(input_type)
    assert res == expected_result

    annotated_type = Annotated[input_type, Field()]  # type: ignore[valid-type]
    assert tformat(annotated_type) == expected_result  # type: ignore[arg-type]


@mark.parametrize("as_alias", [False, True])
def test_format_type_with_root_model_preserved(as_alias):
    class TestModel(RootModel[int | list[str] | Literal[False]]):
        pass

    res = format_type(TestModel, as_alias=as_alias, unpack_root_models=False)
    assert res == "TestModel"


@mark.parametrize("as_alias, expected_result", [(False, "str"), (True, "Str")])
def test_format_type_with_type_alias(as_alias, expected_result):
    type TestType = str
    res = format_type(TestType, as_alias=as_alias)
    assert res == expected_result


@mark.parametrize("as_alias", [False, True])
def test_format_type_with_type_alias_preserved(as_alias):
    type TestType = str
    res = format_type(TestType, as_alias=as_alias, unpack_type_aliases=False)
    assert res == "TestType"


@mark.parametrize("as_alias", [False, True])
@mark.parametrize("unpack_type_aliases", [False, True])
def test_format_type_with_type_alias_remapped(as_alias, unpack_type_aliases):
    type TestType = str
    remap = {"TestType": "RenamedType"}

    res = format_type(
        TestType,
        as_alias=as_alias,
        remap=remap,
        unpack_type_aliases=unpack_type_aliases,
    )
    assert res == "RenamedType"


@mark.parametrize("as_alias", [False, True])
def test_format_type_with_base_model(as_alias):
    class TestModel(BaseModel):
        pass

    res = format_type(TestModel, as_alias=as_alias)
    assert res == "TestModel"


@mark.parametrize("as_alias", [False, True])
def test_format_type_with_base_model_remapped(as_alias):
    class TestModel(BaseModel):
        pass

    remap = {"TestModel": "RenamedModel"}

    res = format_type(TestModel, as_alias=as_alias, remap=remap)
    assert res == "RenamedModel"
