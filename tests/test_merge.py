from types import NoneType
from typing import Union, get_args, get_origin
from unittest.mock import patch

from pydantic import BaseModel, Field, ValidationError
from pydantic_core import PydanticUndefined
from pytest import raises

from type_operators.merge import merge_models, merge_types


def test_merge_models():
    class Model1(BaseModel):
        common_required: str = Field(
            ..., description="Common required field from Model1"
        )
        common_nullable: int | None
        common_optional: str | None = None

        field1: dict = Field(..., description="Field from Model1")

    class Model2(BaseModel):
        common_required: str = Field(
            ..., description="Common required field from Model2"
        )
        common_nullable: int | None
        common_optional: str | None = None

        field2: list = Field(..., description="Field from Model2")

    res = merge_models("MergedModel", models={Model1, Model2})
    assert issubclass(res, BaseModel)
    assert res.__name__ == "MergedModel"

    model_fields = res.model_fields
    assert set(model_fields.keys()) == {
        "common_required",
        "common_nullable",
        "common_optional",
        "field1",
        "field2",
    }

    common_required = model_fields["common_required"]
    assert common_required.annotation is str
    assert common_required.description is None
    assert common_required.is_required() is True

    common_nullable = model_fields["common_nullable"]
    assert get_origin(common_nullable.annotation) is Union
    assert set(get_args(common_nullable.annotation)) == {int, NoneType}
    assert common_nullable.default is PydanticUndefined
    assert common_nullable.is_required() is True

    common_optional = model_fields["common_optional"]
    assert get_origin(common_optional.annotation) is Union
    assert set(get_args(common_optional.annotation)) == {str, NoneType}
    assert common_optional.default is None
    assert common_optional.is_required() is False

    field1 = model_fields["field1"]
    assert get_origin(field1.annotation) is Union
    assert set(get_args(field1.annotation)) == {dict, NoneType}
    assert field1.default is None
    assert field1.description == "Field from Model1"
    assert field1.is_required() is False

    field2 = model_fields["field2"]
    assert get_origin(field2.annotation) is Union
    assert set(get_args(field2.annotation)) == {list, NoneType}
    assert field2.default is None
    assert field2.description == "Field from Model2"
    assert field2.is_required() is False

    with raises(ValidationError, match=r"common_required\s+Field required"):
        res.model_validate({})

    with raises(ValidationError, match=r"common_nullable\s+Field required"):
        res.model_validate({"common_required": "val"})

    parsed_data = res.model_validate(
        {
            "common_required": "val",
            "common_nullable": None,
        }
    )
    assert parsed_data.model_dump() == {
        "common_required": "val",
        "common_nullable": None,
        "common_optional": None,
        "field1": None,
        "field2": None,
    }


def test_merge_models_with_overlap_required_different_types():
    class Model1(BaseModel):
        shared: str

    class Model2(BaseModel):
        shared: int

    res = merge_models("MergedModel", models={Model1, Model2})
    assert set(res.model_fields.keys()) == {"shared"}

    shared = res.model_fields["shared"]
    assert shared.is_required() is True
    assert get_origin(shared.annotation) is Union
    assert set(get_args(shared.annotation)) == {str, int}

    with raises(ValidationError, match=r"shared\s+Field required"):
        res.model_validate({})

    for val in ["some value", 111]:
        parsed_data = res.model_validate({"shared": val})
        assert getattr(parsed_data, "shared", None) == val
        assert parsed_data.model_dump() == {"shared": val}


def test_merge_models_with_partial_overlap():
    class Model1(BaseModel):
        prop1: str
        prop2: int

    class Model2(BaseModel):
        prop1: str
        prop2: int

    class Model3(BaseModel):
        prop1: str

    res = merge_models("MergedModel", models={Model1, Model2, Model3})
    assert set(res.model_fields.keys()) == {"prop1", "prop2"}

    prop1 = res.model_fields["prop1"]
    assert prop1.is_required() is True
    assert prop1.default is PydanticUndefined
    assert prop1.annotation is str

    prop2 = res.model_fields["prop2"]
    assert prop2.is_required() is False
    assert prop2.default is None
    assert get_origin(prop2.annotation) is Union
    assert set(get_args(prop2.annotation)) == {int, type(None)}


def test_merge_models_with_base_model():
    class Base(BaseModel):
        base_field: str = Field(..., description="Field from Base")

    class Model1(Base):
        prop1: str

    class Model2(Base):
        prop2: int

    res = merge_models("MergedModel", models={Model1, Model2}, base_model=Base)

    assert set(res.model_fields.keys()) == {
        "prop1",
        "prop2",
        "base_field",
    }

    prop1 = res.model_fields["prop1"]
    assert prop1.is_required() is False
    assert get_origin(prop1.annotation) is Union
    assert set(get_args(prop1.annotation)) == {str, NoneType}

    prop2 = res.model_fields["prop2"]
    assert prop2.is_required() is False
    assert get_origin(prop2.annotation) is Union
    assert set(get_args(prop2.annotation)) == {int, NoneType}

    base_field = res.model_fields["base_field"]
    assert base_field.is_required() is True
    assert base_field.annotation is str
    assert base_field.description == "Field from Base"

    with raises(ValidationError, match=r"base_field\s+Field required"):
        res.model_validate({})

    parsed_data = res.model_validate({"base_field": "some value"})
    assert getattr(parsed_data, "prop1", None) is None
    assert getattr(parsed_data, "prop2", None) is None
    assert parsed_data.base_field == "some value"
    assert parsed_data.model_dump() == {
        "prop1": None,
        "prop2": None,
        "base_field": "some value",
    }


def test_merge_models_raises_on_insufficient_args():
    with raises(ValueError, match="At least 2 models must be passed to merge_models"):
        merge_models("MergedModel", models=set())

    class SomeModel(BaseModel):
        pass

    with raises(ValueError, match="At least 2 models must be passed to merge_models"):
        merge_models("MergedModel", models={SomeModel})


def test_merge_types():
    with patch("type_operators.merge.format_type") as mock_format_type:
        tname, ttype = merge_types({int, str, list, dict})

        assert tname == mock_format_type.return_value
        mock_format_type.assert_called_once_with(ttype)

        assert get_origin(ttype) is Union
        assert set(get_args(ttype)) == {int, str, list, dict}


def test_merge_types_with_name():
    tname, _ = merge_types({int, str}, name="CustomName")
    assert tname == "CustomName"


def test_merge_types_only_pydantic_models():
    class Model1(BaseModel):
        prop1: str

    class Model2(BaseModel):
        prop2: int

    with patch("type_operators.merge.merge_models") as mock_merge_models:
        tname, ttype = merge_types({Model1, Model2})

        assert tname == "Model1Model2"
        assert ttype == mock_merge_models.return_value
        mock_merge_models.assert_called_once_with(
            "Model1Model2", models={Model1, Model2}
        )


def test_merge_types_only_pydantic_models_with_name():
    class Model1(BaseModel):
        prop1: str

    class Model2(BaseModel):
        prop2: int

    with patch("type_operators.merge.merge_models") as mock_merge_models:
        tname, ttype = merge_types({Model1, Model2}, name="MergedModel")

        assert tname == "MergedModel"
        assert ttype == mock_merge_models.return_value
        mock_merge_models.assert_called_once_with(
            "MergedModel", models={Model1, Model2}
        )


def test_merge_types_only_pydantic_models_with_base():
    class ParentModel(BaseModel):
        pass

    class Model1(ParentModel):
        prop1: str

    class Model2(ParentModel):
        prop2: int

    with patch("type_operators.merge.merge_models") as mock_merge_models:
        tname, ttype = merge_types({Model1, Model2})

        assert tname == "Model1Model2"
        assert ttype == mock_merge_models.return_value
        mock_merge_models.assert_called_once_with(
            "Model1Model2", models={Model1, Model2}, base_model=ParentModel
        )


def test_merge_types_pydantic_models_and_types():
    class Model1(BaseModel):
        prop1: str

    class Model2(BaseModel):
        prop2: int

    class OutputModel(BaseModel):
        output_prop: str

    with patch("type_operators.merge.merge_models", return_value=OutputModel):
        tname, ttype = merge_types({Model1, Model2, dict})

        assert tname == "UnionDictOutputModel"
        assert get_origin(ttype) is Union
        assert set(get_args(ttype)) == {OutputModel, dict}


def test_merge_types_pydantic_models_and_types_with_name():
    class Model1(BaseModel):
        prop1: str

    class Model2(BaseModel):
        prop2: int

    class OutputModel(BaseModel):
        output_prop: str

    with patch("type_operators.merge.merge_models", return_value=OutputModel):
        tname, ttype = merge_types({Model1, Model2, dict}, name="MergedModel")

        assert tname == "MergedModel"
        assert get_origin(ttype) is Union
        assert set(get_args(ttype)) == {OutputModel, dict}


def test_merge_types_raises_on_insufficient_args():
    with raises(ValueError, match="At least 2 types must be passed to merge_types"):
        merge_types(set())

    with raises(ValueError, match="At least 2 types must be passed to merge_types"):
        merge_types({int})
