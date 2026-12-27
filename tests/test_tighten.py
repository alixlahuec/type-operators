from typing import Annotated, Union, get_args, get_origin
from unittest.mock import patch

from pydantic import BaseModel, Field, RootModel
from pydantic.fields import FieldInfo
from pydantic_core import PydanticUndefined
from pytest import mark, raises

from type_operators.tighten import (
    tighten_pydantic_field,
    tighten_pydantic_model,
    tighten_type,
)


def test_tighten_pydantic_field_no_valid_params():
    class SampleModel(BaseModel):
        prop: str = Field(..., description="Field description")

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    with raises(
        ValueError,
        match="At least one of make_required or make_non_nullable must be True.",
    ):
        tighten_pydantic_field(prop_field)


def test_tighten_pydantic_field_with_make_required():
    class SampleModel(BaseModel):
        prop: str | None = Field("some default value", description="Field description")

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    ftype, fdefault = tighten_pydantic_field(prop_field, make_required=True)

    assert get_origin(ftype) is Annotated
    assert get_args(ftype)[0] == Union[str, None]

    field_info = get_args(ftype)[1]
    assert isinstance(field_info, FieldInfo)
    newattributes = field_info.asdict()["attributes"]
    oldattributes = prop_field.asdict()["attributes"]
    # omit the default attribute for comparison
    newattributes.pop("default"), oldattributes.pop("default")
    assert newattributes == oldattributes

    assert fdefault == Ellipsis


def test_tighten_pydantic_field_with_make_non_nullable():
    class SampleModel(BaseModel):
        prop: str | None = Field("some default value", description="Field description")

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    ftype, fdefault = tighten_pydantic_field(prop_field, make_non_nullable=True)

    assert get_origin(ftype) is Annotated
    assert get_args(ftype)[0] == str

    field_info = get_args(ftype)[1]
    assert isinstance(field_info, FieldInfo)
    newattributes = field_info.asdict()["attributes"]
    oldattributes = prop_field.asdict()["attributes"]
    assert newattributes == oldattributes

    assert fdefault == "some default value"


def test_tighten_pydantic_field_with_make_required_and_make_non_nullable():
    class SampleModel(BaseModel):
        prop: str | None = Field("some default value", description="Field description")

    prop_field = SampleModel.model_fields.get("prop")
    assert isinstance(prop_field, FieldInfo)

    ftype, fdefault = tighten_pydantic_field(
        prop_field, make_required=True, make_non_nullable=True
    )

    assert get_origin(ftype) is Annotated
    assert get_args(ftype)[0] == str

    field_info = get_args(ftype)[1]
    assert isinstance(field_info, FieldInfo)
    newattributes = field_info.asdict()["attributes"]
    oldattributes = prop_field.asdict()["attributes"]
    # omit the default attribute for comparison
    newattributes.pop("default"), oldattributes.pop("default")
    assert newattributes == oldattributes

    assert fdefault == Ellipsis


def test_tighten_pydantic_model_invalid_params():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    with raises(ValueError):
        tighten_pydantic_model(SampleModel)


def test_tighten_pydantic_model_with_strip_field_defaults():
    class SampleModel(BaseModel):
        str_prop: str = Field("some default value", description="A string prop")
        int_prop: int
        optional_prop: str | None = None
        list_prop: list[str] = Field(default_factory=list)

    res = tighten_pydantic_model(SampleModel, strip_field_defaults=True)
    assert issubclass(res, BaseModel)

    model_fields = res.model_fields
    assert model_fields["str_prop"].annotation == str
    assert model_fields["str_prop"].default is PydanticUndefined
    assert model_fields["str_prop"].is_required() is True

    assert model_fields["int_prop"].annotation == int
    assert model_fields["int_prop"].default is PydanticUndefined
    assert model_fields["int_prop"].is_required() is True

    assert model_fields["optional_prop"].annotation == Union[str, None]
    assert model_fields["optional_prop"].default is PydanticUndefined
    assert model_fields["optional_prop"].is_required() is True

    assert model_fields["list_prop"].annotation == list[str]
    assert model_fields["list_prop"].default is PydanticUndefined
    assert model_fields["list_prop"].default_factory is None
    assert model_fields["list_prop"].is_required() is True


def test_tighten_pydantic_model_with_tighten_field_types():
    class SampleModel(BaseModel):
        str_prop: str = Field("some default value", description="A string prop")
        int_prop: int
        optional_prop: str | None = None
        optional_prop_str_default: str | None = "some default value"
        list_prop: list[str] = Field(default_factory=list)

    res = tighten_pydantic_model(SampleModel, tighten_field_types=True)
    assert issubclass(res, BaseModel)

    model_fields = res.model_fields
    assert model_fields["str_prop"].annotation == str
    assert model_fields["str_prop"].default == "some default value"
    assert model_fields["str_prop"].is_required() is False

    assert model_fields["int_prop"].annotation == int
    assert model_fields["int_prop"].default is PydanticUndefined
    assert model_fields["int_prop"].is_required() is True

    assert model_fields["optional_prop"].annotation == str
    assert model_fields["optional_prop"].default is PydanticUndefined
    assert model_fields["optional_prop"].is_required() is True

    assert model_fields["optional_prop_str_default"].annotation == str
    assert model_fields["optional_prop_str_default"].default == "some default value"
    assert model_fields["optional_prop_str_default"].is_required() is False

    assert model_fields["list_prop"].annotation == list[str]
    assert model_fields["list_prop"].default is PydanticUndefined
    assert model_fields["list_prop"].default_factory is not None
    assert model_fields["list_prop"].is_required() is False


def test_tighten_pydantic_model_with_specific_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field("some default value", description="A string prop")
        int_prop: int
        optional_prop: str | None = None
        list_prop: list[str] = Field(default_factory=list)

    fields_to_tighten = {"optional_prop"}

    res = tighten_pydantic_model(
        SampleModel,
        fields=fields_to_tighten,
        strip_field_defaults=True,
        tighten_field_types=True,
    )
    assert issubclass(res, BaseModel)

    model_fields = res.model_fields
    assert model_fields["str_prop"].annotation == str
    assert model_fields["str_prop"].default == "some default value"
    assert model_fields["str_prop"].is_required() is False

    assert model_fields["int_prop"].annotation == int
    assert model_fields["int_prop"].default is PydanticUndefined
    assert model_fields["int_prop"].is_required() is True

    assert model_fields["optional_prop"].annotation == str
    assert model_fields["optional_prop"].default is PydanticUndefined
    assert model_fields["optional_prop"].is_required() is True

    assert model_fields["list_prop"].annotation == list[str]
    assert model_fields["list_prop"].default is PydanticUndefined
    assert model_fields["list_prop"].default_factory is not None
    assert model_fields["list_prop"].is_required() is False


@mark.parametrize(
    "input_type, expected_result",
    [
        (str | None, str),
        (int | None, int),
        (bool | None, bool),
        (list | None, list),
        (list[str | None], list[str]),
        (dict[str, bool | None], dict[str, bool]),
    ],
)
def test_tighten_type(input_type, expected_result):
    res = tighten_type(input_type)
    assert res == expected_result

    as_root_model = RootModel[input_type]  # type: ignore[valid-type]
    assert tighten_type(as_root_model) == expected_result

    as_annotated = Annotated[input_type, Field()]  # type: ignore[valid-type]
    assert tighten_type(as_annotated) == expected_result  # type: ignore[arg-type]

    type AsTypeAlias = input_type  # type: ignore[valid-type]
    assert tighten_type(AsTypeAlias) == expected_result


@mark.parametrize("strip_pydantic_defaults", [False, True])
def test_tighten_type_with_pydantic_model(strip_pydantic_defaults):
    class TestModel(BaseModel):
        pass

    with patch(
        "type_operators.tighten.tighten_pydantic_model"
    ) as mock_tighten_pydantic_model:
        res = tighten_type(TestModel, strip_pydantic_defaults=strip_pydantic_defaults)
        assert res == mock_tighten_pydantic_model.return_value
        mock_tighten_pydantic_model.assert_called_once_with(
            TestModel,
            strip_field_defaults=strip_pydantic_defaults,
            tighten_field_types=True,
        )
