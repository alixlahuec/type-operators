from pydantic import BaseModel, Field
from pytest import mark

from type_operators.omit import omit


def test_omit_no_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    res = omit(SampleModel, fields=set(), name="NewModel")
    assert issubclass(res, BaseModel)
    assert res.__name__ == "NewModel"

    for k, v in SampleModel.model_fields.items():
        assert res.model_fields[k].asdict() == v.asdict()


def test_omit_absent_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    res = omit(SampleModel, fields=set(), name="NewModel")
    assert issubclass(res, BaseModel)
    assert res.__name__ == "NewModel"

    for k, v in SampleModel.model_fields.items():
        assert res.model_fields[k].asdict() == v.asdict()


@mark.parametrize(
    "fields",
    [{"str_prop"}, {"int_prop", "optional_prop", "list_prop"}],
)
def test_omit_with_valid_fields(fields):
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    res = omit(SampleModel, fields=fields, name="NewModel")
    assert issubclass(res, BaseModel)

    for k, v in SampleModel.model_fields.items():
        if k in fields:
            assert k not in res.model_fields
        else:
            assert res.model_fields[k].asdict() == v.asdict()
