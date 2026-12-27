from enum import Enum
from functools import partial
from typing import Annotated, Any, Literal, Union, get_args, get_origin
from unittest.mock import patch

from pydantic import BaseModel, Field, RootModel
from pydantic.fields import FieldInfo
from pydantic_core import PydanticUndefined
from pytest import mark

from type_operators.loosen import (
    loosen_pydantic_field,
    loosen_pydantic_model,
    loosen_type,
)


class IntegerEnum(int, Enum):
    enum_key = 49


class StringEnum(str, Enum):
    enum_key = "enum_value"


def test_loosen_pydantic_field():
    class SampleModel(BaseModel):
        prop: str = Field(..., description="Field description")

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    with patch("type_operators.loosen.loosen_type") as mock_loosen_type:
        ftype, fdefault = loosen_pydantic_field(prop_field)

        assert fdefault is None

        assert get_origin(ftype) is Annotated
        newtype, newfield = get_args(ftype)
        assert newtype == mock_loosen_type.return_value
        assert newfield.description == "Field description"

        mock_loosen_type.assert_called_once_with(
            prop_field.annotation, include_null=True
        )


def test_loosen_pydantic_field_with_field_type_preserved():
    class SampleModel(BaseModel):
        prop: StringEnum = Field()

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    with patch("type_operators.loosen.loosen_type") as mock_loosen_type:
        ftype, fdefault = loosen_pydantic_field(prop_field, loosen_field_type=False)

        assert fdefault is None

        assert get_origin(ftype) is Annotated
        newtype, _ = get_args(ftype)
        assert get_origin(newtype) is Union
        assert set(get_args(newtype)) == {prop_field.annotation, type(None)}

        mock_loosen_type.assert_not_called()


def test_loosen_pydantic_field_strips_default_factory():
    class SampleModel(BaseModel):
        prop: list[str] = Field(default_factory=list)

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    with patch("type_operators.loosen.loosen_type") as mock_loosen_type:
        ftype, fdefault = loosen_pydantic_field(prop_field)

        assert fdefault is None

        assert get_origin(ftype) is Annotated
        newtype, newfield = get_args(ftype)
        assert newtype == mock_loosen_type.return_value
        assert newfield.default_factory is None


def test_loosen_pydantic_field_strips_discriminator():
    class Model1(BaseModel):
        type: Literal["t1"]

    class Model2(BaseModel):
        type: Literal["t2"]

    class SampleModel(BaseModel):
        prop: Model1 | Model2 = Field(..., discriminator="type")

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    with patch("type_operators.loosen.loosen_type") as mock_loosen_type:
        ftype, fdefault = loosen_pydantic_field(prop_field)

        assert fdefault is None

        assert get_origin(ftype) is Annotated
        newtype, newfield = get_args(ftype)
        assert newtype == mock_loosen_type.return_value
        assert newfield.discriminator is None


def test_loosen_pydantic_model():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    res = loosen_pydantic_model(SampleModel)
    assert issubclass(res, BaseModel)

    model_fields = res.model_fields
    assert model_fields["str_prop"].annotation == Union[str, None]
    assert model_fields["str_prop"].default is None
    assert model_fields["str_prop"].description == "A string prop"
    assert model_fields["str_prop"].is_required() is False

    assert model_fields["int_prop"].annotation == Union[int, None]
    assert model_fields["int_prop"].default is None
    assert model_fields["int_prop"].is_required() is False

    assert model_fields["optional_prop"].annotation == Union[str, None]
    assert model_fields["optional_prop"].default is None
    assert model_fields["optional_prop"].is_required() is False

    assert model_fields["list_prop"].annotation == Union[list[str], None]
    assert model_fields["list_prop"].default is None
    assert model_fields["list_prop"].default_factory is None
    assert model_fields["list_prop"].is_required() is False


def test_loosen_pydantic_model_with_specific_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    fields_to_loosen = {"int_prop", "list_prop"}

    res = loosen_pydantic_model(SampleModel, fields=fields_to_loosen)
    assert issubclass(res, BaseModel)

    model_fields = res.model_fields
    assert model_fields["str_prop"].annotation == str
    assert model_fields["str_prop"].default is PydanticUndefined
    assert model_fields["str_prop"].description == "A string prop"
    assert model_fields["str_prop"].is_required() is True

    assert model_fields["int_prop"].annotation == Union[int, None]
    assert model_fields["int_prop"].default is None
    assert model_fields["int_prop"].is_required() is False

    assert model_fields["optional_prop"].annotation == Union[str, None]
    assert model_fields["optional_prop"].default is PydanticUndefined
    assert model_fields["optional_prop"].is_required() is True

    assert model_fields["list_prop"].annotation == Union[list[str], None]
    assert model_fields["list_prop"].default is None
    assert model_fields["list_prop"].default_factory is None
    assert model_fields["list_prop"].is_required() is False


def test_loosen_pydantic_model_flatten_to_dict():
    class SampleModel(BaseModel):
        some_prop: str

    res = loosen_pydantic_model(SampleModel, flatten_to_dict=True)
    assert res == dict[str, Any]


@mark.parametrize(
    "input_type, expected_result",
    [
        (None, type(None)),
        (str, str),
        (int, int),
        (float, float),
        (bool, bool),
        (Literal["some value"], str),
        (Literal[42], int),
        (Literal[3.14], float),
        (Literal[False], bool),
        (IntegerEnum, int),
        (StringEnum, str),
        (Union[str, IntegerEnum], Union[str, int]),
        (
            tuple[StringEnum, IntegerEnum, list[bool]],
            Union[tuple[str, int, list[bool]]],
        ),
        (list, Union[list]),
        (list[str | IntegerEnum | Literal[False]], Union[list[str | int | bool]]),
        (dict, Union[dict]),
        (
            dict[StringEnum, str | IntegerEnum | Literal[False]],
            Union[dict[str, str | int | bool]],
        ),
    ],
)
def test_loosen_type(input_type, expected_result):
    res = loosen_type(input_type)
    assert res == expected_result

    as_root_model = RootModel[input_type]  # type: ignore[valid-type]
    assert loosen_type(as_root_model) == expected_result

    as_annotated = Annotated[input_type, Field()]  # type: ignore[valid-type]
    assert loosen_type(as_annotated) == expected_result  # type: ignore[arg-type]

    type AsTypeAlias = input_type  # type: ignore[valid-type]
    assert loosen_type(AsTypeAlias) == expected_result


@mark.parametrize(
    "input_type, expected_result",
    [
        (None, Union[None]),
        (str, Union[str, None]),
        (int, Union[int, None]),
        (float, Union[float, None]),
        (bool, Union[bool, None]),
        (Literal["some value"], Union[str, None]),
        (Literal[42], Union[int, None]),
        (Literal[3.14], Union[float, None]),
        (Literal[False], Union[bool, None]),
        (IntegerEnum, Union[int, None]),
        (StringEnum, Union[str, None]),
        (Union[str, IntegerEnum], Union[str, int, None]),
        (list, Union[list, None]),
        (list[str | IntegerEnum | Literal[False]], Union[list[str | int | bool], None]),
        (
            tuple[StringEnum, IntegerEnum, list[bool]],
            Union[tuple[str, int, list[bool]], None],
        ),
        (dict, Union[dict, None]),
        (
            dict[StringEnum, str | IntegerEnum | Literal[False]],
            Union[dict[str, str | int | bool], None],
        ),
    ],
)
def test_loosen_type_with_include_null(input_type, expected_result):
    loosen = partial(loosen_type, include_null=True)
    res = loosen(input_type)
    assert res == expected_result

    as_root_model = RootModel[input_type]  # type: ignore[valid-type]
    assert loosen(as_root_model) == expected_result

    as_annotated = Annotated[input_type, Field()]  # type: ignore[valid-type]
    assert loosen(as_annotated) == expected_result  # type: ignore[arg-type]

    type AsTypeAlias = input_type  # type: ignore[valid-type]
    assert loosen(AsTypeAlias) == expected_result


@mark.parametrize("strip_pydantic_models", [False, True])
def test_loosen_type_with_pydantic_model(strip_pydantic_models):
    class TestModel(BaseModel):
        pass

    with patch(
        "type_operators.loosen.loosen_pydantic_model"
    ) as mock_loosen_pydantic_model:
        res = loosen_type(TestModel, strip_pydantic_models=strip_pydantic_models)
        assert res == mock_loosen_pydantic_model.return_value
        mock_loosen_pydantic_model.assert_called_once_with(
            TestModel, flatten_to_dict=strip_pydantic_models
        )


@mark.parametrize("strip_pydantic_models", [False, True])
def test_loosen_type_with_pydantic_model_include_null(strip_pydantic_models):
    class TestModel(BaseModel):
        pass

    with patch(
        "type_operators.loosen.loosen_pydantic_model"
    ) as mock_loosen_pydantic_model:
        res = loosen_type(
            TestModel, include_null=True, strip_pydantic_models=strip_pydantic_models
        )
        assert res == Union[mock_loosen_pydantic_model.return_value, None]
        mock_loosen_pydantic_model.assert_called_once_with(
            TestModel, flatten_to_dict=strip_pydantic_models
        )
