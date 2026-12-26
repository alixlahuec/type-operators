from pathlib import Path
from unittest.mock import patch

from pydantic import BaseModel, Field
from pytest import mark, raises

from type_operators.cli import (
    run_deep_partial,
    run_merge,
    run_omit,
    run_pick,
    run_require,
)
from type_operators.cli.collect import CollectedModule
from type_operators.cli.options import IncludeModeEnum


@mark.parametrize("type_suffix", ["", "CustomSuffix"])
def test_run_deep_partial(tmp_path, snapshot, type_suffix):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class SampleModel(BaseModel):
        prop: str

    entities = {
        "SampleUnionType": int | str,
        "SampleModelType": SampleModel,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_deep_partial(
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_suffix=type_suffix,
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.EXTEND
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


@mark.parametrize("type_name", [None, "ExplicitTypeName"])
def test_run_merge(tmp_path, snapshot, type_name):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class SampleModel(BaseModel):
        prop: str

    entities = {
        "SampleUnionType": int | str,
        "SampleModelType": SampleModel,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_merge(
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_name=type_name,
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.RESTRICT
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


@mark.parametrize("type_name", [None, "ExplicitTypeName"])
def test_run_merge_with_multiple_pydantic_models(tmp_path, snapshot, type_name):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class Model1(BaseModel):
        type: str
        prop1: int

    class Model2(BaseModel):
        type: str
        prop2: dict[str, str]

    entities = {
        "SampleModel1": Model1,
        "SampleModel2": Model2,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_merge(
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_name=type_name,
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.RESTRICT
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


@mark.parametrize("type_suffix", ["", "CustomSuffix"])
def test_run_omit(tmp_path, snapshot, type_suffix):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class SampleModel(BaseModel):
        prop: str = Field(..., description="Sample field description")
        prop_to_remove: int

    entities = {
        "SampleModelType": SampleModel,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_omit(
            fields=["prop_to_remove"],
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_suffix=type_suffix,
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.RESTRICT
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


@mark.parametrize("type_suffix", ["", "CustomSuffix"])
def test_run_pick(tmp_path, snapshot, type_suffix):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class SampleModel(BaseModel):
        prop: str = Field(..., description="Sample field description")
        prop_to_remove: int

    entities = {
        "SampleModelType": SampleModel,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_pick(
            fields=["prop"],
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_suffix=type_suffix,
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.RESTRICT
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


@mark.parametrize("type_suffix", ["", "CustomSuffix"])
def test_run_require(tmp_path, snapshot, type_suffix):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class SampleModel(BaseModel):
        prop: str | None = None
        str_prop: str = Field(..., description="A string prop")
        optional_prop: str = Field("some default value")
        nullable_prop: int | None
        nullable_optional_prop: str | None = None
        optional_field: bool | None = Field(None, description="An optional field")
        list_prop: list[str] = Field(default_factory=list)

    entities = {
        "SampleModelType": SampleModel,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_require(
            all_fields=False,
            fields=[
                "str_prop",
                "nullable_prop",
                "optional_prop",
                "optional_field",
                "list_prop",
            ],
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_suffix=type_suffix,
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.RESTRICT
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


def test_run_require_all_fields(tmp_path, snapshot):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    class SampleModel(BaseModel):
        prop: str | None = None
        str_prop: str = Field(..., description="A string prop")
        optional_prop: str = Field("some default value")
        nullable_prop: int | None
        nullable_optional_prop: str | None = None
        optional_field: bool | None = Field(None, description="An optional field")
        list_prop: list[str] = Field(default_factory=list)

    entities = {
        "SampleModelType": SampleModel,
    }
    mock_collected_module = CollectedModule(entities=entities)

    with patch(
        "type_operators.cli.collect_types_from_module",
        return_value=mock_collected_module,
    ) as mock_collect_types_from_module:
        run_require(
            all_fields=True,
            fields=[],
            include=include,
            input_path=input_path,
            output_path=output_path,
            type_suffix="",
        )

        mock_collect_types_from_module.assert_called_once_with(
            input_path, include=include, include_mode=IncludeModeEnum.RESTRICT
        )

    assert output_path.exists()
    assert output_path.read_text() == snapshot


def test_run_require_rejects_conflicting_fields_options(tmp_path, snapshot):
    include = ["SampleType"]
    input_path = Path(tmp_path / "input.py")
    output_path = Path(tmp_path / "output.py")

    with raises(
        ValueError,
        match="Cannot set --all-fields and --fields together - at most one must be set.",
    ):
        run_require(
            all_fields=True,
            fields=["some_prop"],
            include=include,
            input_path=input_path,
            output_path=output_path,
        )
