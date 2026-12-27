from typing import Annotated, Union, get_args, get_origin

from pydantic import BaseModel, Field
from pydantic.fields import FieldInfo
from pytest import raises

from type_operators.tighten import tighten_pydantic_field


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
