from pydantic import BaseModel, Field
from pydantic_core import PydanticUndefined

from type_operators.require import require


def test_require_absent_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        nullable_prop: int | None
        optional_prop: str | None = None
        list_prop: list[str] = Field(default_factory=list)

    res = require(SampleModel, fields=set("absent_field"))
    assert issubclass(res, BaseModel)

    for k, v in SampleModel.model_fields.items():
        assert res.model_fields[k].asdict() == v.asdict()


def test_require_with_valid_fields():
    class SampleModel(BaseModel):
        prop: str | None = None
        str_prop: str = Field(..., description="A string prop")
        optional_prop: str = Field("some default value")
        nullable_prop: int | None
        nullable_optional_prop: str | None = None
        optional_field: bool | None = Field(None, description="An optional field")
        list_prop: list[str] = Field(default_factory=list)

    fields_to_require = {
        "str_prop",
        "nullable_prop",
        "nullable_optional_prop",
        "optional_prop",
        "optional_field",
        "list_prop",
    }

    res = require(SampleModel, fields=fields_to_require)
    assert issubclass(res, BaseModel)

    for k, v in res.model_fields.items():
        assert (
            v.asdict()["annotation"]
            == SampleModel.model_fields[k].asdict()["annotation"]
        )
        if k in fields_to_require:
            assert v.asdict()["attributes"].get("default_factory") is None
            assert v.default is PydanticUndefined
        else:
            assert (
                v.asdict()["attributes"]
                == SampleModel.model_fields[k].asdict()["attributes"]
            )
            assert v.default == SampleModel.model_fields[k].default


def test_require_all():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        optional_prop: str = Field("some default value")
        nullable_prop: int | None
        nullable_optional_prop: str | None = None
        optional_field: bool | None = Field(None, description="An optional field")
        list_prop: list[str] = Field(default_factory=list)

    res = require(SampleModel, fields="*")
    assert issubclass(res, BaseModel)

    for k, v in res.model_fields.items():
        assert (
            v.asdict()["annotation"]
            == SampleModel.model_fields[k].asdict()["annotation"]
        )
        assert v.asdict()["attributes"].get("default_factory") is None
        assert v.default is PydanticUndefined
