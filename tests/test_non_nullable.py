from pydantic import BaseModel, Field
from pydantic_core import PydanticUndefined

from type_operators.non_nullable import non_nullable
from type_operators.utils import flatten_type


def test_non_nullable_absent_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        nullable_prop: int | None
        optional_prop: str | None = None
        list_prop: list[str] = Field(default_factory=list)

    res = non_nullable(SampleModel, fields=set("absent_field"))
    assert issubclass(res, BaseModel)

    for k, v in SampleModel.model_fields.items():
        assert res.model_fields[k].asdict() == v.asdict()


def test_non_nullable_with_valid_fields():
    class SampleModel(BaseModel):
        prop: str | None = None
        str_prop: str = Field(..., description="A string prop")
        optional_prop: str = Field("some default value")
        nullable_prop: int | None
        nullable_optional_prop: str | None = None
        optional_field: bool | None = Field(None, description="An optional field")
        list_prop: list[str] = Field(default_factory=list)

    fields_to_target = {
        "str_prop",
        "nullable_prop",
        "nullable_optional_prop",
        "optional_prop",
        "optional_field",
        "list_prop",
    }

    res = non_nullable(SampleModel, fields=fields_to_target)
    assert issubclass(res, BaseModel)

    for k, v in res.model_fields.items():
        if k in fields_to_target:
            assert flatten_type(v.asdict()["annotation"]).isdisjoint({type(None)})

            newattributes = v.asdict()["attributes"]
            oldattributes = SampleModel.model_fields[k].asdict()["attributes"]
            # omit the default attribute for comparison
            newattributes.pop("default"), oldattributes.pop("default")

            assert newattributes == oldattributes

            assert v.default is not None
            assert v.default in {SampleModel.model_fields[k].default, PydanticUndefined}
        else:
            assert v.asdict() == SampleModel.model_fields[k].asdict()


def test_non_nullable_all():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        optional_prop: str = Field("some default value")
        nullable_prop: int | None
        nullable_optional_prop: str | None = None
        optional_field: bool | None = Field(None, description="An optional field")
        list_prop: list[str] = Field(default_factory=list)

    res = non_nullable(SampleModel, fields="*")
    assert issubclass(res, BaseModel)

    for k, v in res.model_fields.items():
        assert flatten_type(v.asdict()["annotation"]).isdisjoint({type(None)})

        newattributes = v.asdict()["attributes"]
        oldattributes = SampleModel.model_fields[k].asdict()["attributes"]
        # omit the default attribute for comparison
        newattributes.pop("default"), oldattributes.pop("default")
        assert newattributes == oldattributes

        assert v.default is not None
        assert v.default in {SampleModel.model_fields[k].default, PydanticUndefined}
