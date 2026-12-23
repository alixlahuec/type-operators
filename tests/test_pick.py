from pydantic import BaseModel, Field
from pytest import mark, raises

from type_operators.pick import pick


def test_pick_no_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")

    with raises(ValueError, match="At least 1 field name must be passed to pick"):
        pick(SampleModel, fields=set())


def test_pick_with_absent_field():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int

    with raises(
        ValueError, match="At least one of the provided fields must exist on the model."
    ):
        pick(SampleModel, fields={"absent_field"})


def test_pick_with_mixed_fields():
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int

    res = pick(SampleModel, fields={"absent_field", "str_prop"})
    assert issubclass(res, BaseModel)
    assert "int_prop" not in res.model_fields
    assert "str_prop" in res.model_fields
    assert (
        res.model_fields["str_prop"].asdict()
        == SampleModel.model_fields["str_prop"].asdict()
    )


@mark.parametrize(
    "fields",
    [{"str_prop"}, {"int_prop", "optional_prop", "list_prop"}],
)
def test_pick_with_valid_fields(fields):
    class SampleModel(BaseModel):
        str_prop: str = Field(..., description="A string prop")
        int_prop: int
        optional_prop: str | None
        list_prop: list[str] = Field(default_factory=list)

    res = pick(SampleModel, fields=fields)
    assert issubclass(res, BaseModel)

    for k, v in SampleModel.model_fields.items():
        if k in fields:
            assert res.model_fields[k].asdict() == v.asdict()
        else:
            assert k not in res.model_fields
