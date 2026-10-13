from enum import Enum
from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field, RootModel
from pytest import mark, raises

from type_operators.utils import (
    find_common_base_model,
    flatten_type,
    get_enum_base,
    get_literal_bases,
    is_pydantic_subclass,
    is_type_reference,
    pascalize,
    quote_string,
    sort_types,
)


class IntEnum(int, Enum):
    enum_key = 49


class StringEnum(str, Enum):
    enum_key = "enum_value"


def test_find_common_base_model():
    class Grandparent(BaseModel):
        pass

    class Parent(Grandparent):
        pass

    class Child1(Parent):
        pass

    class Child2(Parent):
        pass

    res = find_common_base_model(Child1, Child2)
    assert res == Parent


def test_find_common_base_model_partial_base_only():
    class Parent(BaseModel):
        pass

    class Child1(Parent):
        pass

    class Child2(Parent):
        pass

    class AnotherModel(BaseModel):
        pass

    res = find_common_base_model(Child1, Child2, AnotherModel)
    assert res is None


def test_find_common_base_model_ignores_irrelevant_bases():
    class Parent:
        pass

    class Child1(Parent, BaseModel):
        pass

    class Child2(Parent, BaseModel):
        pass

    res = find_common_base_model(Child1, Child2)
    assert res is None


@mark.parametrize(
    "input_type, expected_result",
    [
        (None, {type(None)}),
        (type(None), {type(None)}),
        (str, {str}),
        (int, {int}),
        (bool, {bool}),
        (float, {float}),
        (list, {list}),
        (dict, {dict}),
        (list[str | int], {list[str | int]}),
        (dict[str, dict], {dict[str, dict]}),
        (tuple[int, bool, str], {tuple[int, bool, str]}),
        (IntEnum, {IntEnum}),
        (StringEnum, {StringEnum}),
        (Literal[42], {Literal[42]}),
        (Literal[StringEnum.enum_key], {Literal[StringEnum.enum_key]}),
        (Union[str, int], {str, int}),
    ],
)
def test_flatten_type(input_type, expected_result):
    res = flatten_type(input_type)
    assert res == expected_result


@mark.parametrize("enum, expected_base", [(StringEnum, str), (IntEnum, int)])
def test_get_enum_base(enum, expected_base):
    res = get_enum_base(enum)
    assert res is expected_base


def test_get_enum_base_raises_if_no_base_found():
    class NoBaseEnum(Enum):
        pass

    with raises(
        LookupError, match="Could not parse the base type for enum `NoBaseEnum`"
    ):
        get_enum_base(NoBaseEnum)


@mark.parametrize(
    "input_type, expected_bases",
    [
        (Literal["some value"], {str}),
        (Literal[42], {int}),
        (Literal[False], {bool}),
        (Literal[StringEnum.enum_key], {str}),
        (Literal[IntEnum.enum_key], {int}),
        (Literal["some value", StringEnum.enum_key], {str}),
        (Literal[42, IntEnum.enum_key], {int}),
        (
            Literal["some value", 42, False, StringEnum.enum_key, IntEnum.enum_key],
            {str, int, bool},
        ),
    ],
)
def test_get_literal_bases(input_type, expected_bases):
    res = get_literal_bases(input_type)
    assert res == expected_bases


def test_is_pydantic_subclass():
    class Subclass(BaseModel):
        pass

    class SampleRootModel(RootModel[int]):
        pass

    RootModelRef = RootModel[bool]

    assert is_pydantic_subclass(Subclass) is True
    assert is_pydantic_subclass(SampleRootModel) is True
    assert is_pydantic_subclass(RootModelRef) is True


@mark.parametrize("input_cls", [RootModel, BaseModel])
def test_is_pydantic_subclass_ignores_bare_classes(input_cls):
    assert is_pydantic_subclass(input_cls) is False


def test_is_pydantic_subclass_ignores_non_pydantic_classes():
    class SampleClass:
        pass

    class SampleChildClass(SampleClass):
        pass

    assert is_pydantic_subclass(SampleClass) is False
    assert is_pydantic_subclass(SampleChildClass) is False

    assert is_pydantic_subclass(Enum) is False


def test_is_pydantic_subclass_ignores_non_classes():
    assert is_pydantic_subclass(str) is False


@mark.parametrize(
    "input",
    [
        StringEnum,
        IntEnum,
        Union[int, str],
        int | str,
        Literal[42, "some value"],
        Literal[StringEnum.enum_key],
        Literal[IntEnum.enum_key],
        Annotated[Literal[42], Field()],
        dict[str, str],
        list[int],
        tuple[str, int],
    ],
)
def test_is_type_reference(input):
    assert is_type_reference(input) is True


def test_is_type_reference_type_alias():
    type SampleAlias = int
    assert is_type_reference(SampleAlias) is True


@mark.parametrize(
    "input_string, expected_result",
    [
        ("some_value", "SomeValue"),
        ("some value", "SomeValue"),
        ("aujourd'hui / today", "AujourdhuiToday"),
        ("str | float | SomeModel", "StrFloatSomeModel"),
    ],
)
def test_pascalize(input_string, expected_result):
    res = pascalize(input_string)
    assert res == expected_result


def test_quote_string():
    assert quote_string("sample text") == '"sample text"'


def test_sort_types():
    assert sort_types(
        {tuple[str, int], bool, int, Literal[42], StringEnum, IntEnum}  # type: ignore[arg-type]
    ) == [
        bool,
        int,
        IntEnum,
        StringEnum,
        tuple[str, int],
        Literal[42],
    ]


def test_sort_types_with_null():
    assert sort_types({tuple[str, int], type(None), Literal[42]}) == [  # type: ignore[arg-type]
        tuple[str, int],
        Literal[42],
        type(None),
    ]
