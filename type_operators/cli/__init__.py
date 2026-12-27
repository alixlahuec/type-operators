from pathlib import Path
from types import UnionType
from typing import Literal

import typer
from pydantic import BaseModel

from type_operators.cli.collect import collect_types_from_module
from type_operators.cli.deep_partial import deep_partial
from type_operators.cli.options import (
    Include,
    IncludeMode,
    IncludeModeEnum,
    InputPath,
    OutputPath,
)
from type_operators.codegen import generate_types
from type_operators.merge import merge_types
from type_operators.omit import omit
from type_operators.pick import pick
from type_operators.require import require
from type_operators.utils import pascalize

app = typer.Typer()


@app.command("deep_partial")
def run_deep_partial(
    *,
    include: Include = [],
    include_mode: IncludeMode = IncludeModeEnum.EXTEND,
    input_path: InputPath,
    merge_pydantic_models: bool = typer.Option(
        True,
        "--merge-pydantic-models",
        help="If Pydantic models should be merged together when processing a union type.",
    ),
    output_path: OutputPath = Path(".", "deep_partial.generated.py"),
    type_suffix: str = typer.Option(
        "",
        "--type-suffix",
        help="A suffix to use for producing the names of the generated types.",
    ),
):
    """Generate a permissive version of the provided type(s)."""
    collection = collect_types_from_module(
        input_path,
        include=include,
        include_mode=include_mode,
    )

    collection.echo_results()

    # Transform, rename, and group the resulting types
    remap: dict[str, str] = {
        k: k + type_suffix for k, _v in collection.entities.items()
    }
    models: dict[str, type[BaseModel]] = {}
    non_model_types: dict[str, type | UnionType] = {}

    for k, v in collection.entities.items():
        try:
            tname = remap[k]
            ttype = deep_partial(v, merge_pydantic_models=merge_pydantic_models)

            if isinstance(ttype, type) and issubclass(ttype, BaseModel):
                models[tname] = ttype
            else:
                non_model_types[tname] = ttype

        except Exception:  # pragma: no cover
            print(f"Failed to process entity {k}, {v}")
            raise

    # Render the output
    generate_types(
        output_path,
        models=models,
        non_model_types=non_model_types,
        remap=remap,
    )


@app.command("merge")
def run_merge(
    *,
    include: list[str] = typer.Option(),
    input_path: InputPath,
    output_path: OutputPath = Path(".") / "merge.generated.py",
    type_name: str | None = typer.Option(
        None,
        "--type-name",
        help="The name to use for the generated type.",
    ),
):
    """Merge the provided types into a single type."""
    collection = collect_types_from_module(
        input_path,
        include=include,
        include_mode=IncludeModeEnum.RESTRICT,
    )

    collection.echo_results()

    tname, ttype = merge_types(set(collection.entities.values()), name=type_name)

    models: dict[str, type[BaseModel]] = {}
    non_model_types: dict[str, type | UnionType] = {}

    if isinstance(ttype, type) and issubclass(ttype, BaseModel):
        models[tname] = ttype
    else:
        non_model_types[tname] = ttype

    # Render the output
    generate_types(
        output_path,
        models=models,
        non_model_types=non_model_types,
        remap={},
        unpack_enum_values=False,
    )


@app.command("omit")
def run_omit(
    *,
    fields: list[str] = typer.Option(),
    include: list[str] = typer.Option(),
    include_mode: IncludeMode = IncludeModeEnum.RESTRICT,
    input_path: InputPath,
    output_path: OutputPath = Path(".") / "omit.generated.py",
    type_suffix: str | None = typer.Option(
        None,
        "--type-suffix",
        help="A suffix to use for producing the names of the generated types.",
    ),
):
    """Remove the provided fields from Pydantic models."""
    collection = collect_types_from_module(
        input_path,
        include=include,
        include_mode=include_mode,
    )

    collection.echo_results()

    _fields = set(fields)
    _type_suffix = type_suffix or "".join(pascalize(s) for s in ["Without", *fields])

    # Filter & rename the collected types
    remap: dict[str, str] = {
        k: k + _type_suffix
        for k, v in collection.entities.items()
        if isinstance(v, type) and issubclass(v, BaseModel)
    }
    models: dict[str, type[BaseModel]] = {}

    for k, v in collection.entities.items():
        if not (isinstance(v, type) and issubclass(v, BaseModel)):  # pragma: no cover
            continue

        try:
            tname = remap[k]
            ttype = omit(v, fields=_fields)
            models[tname] = ttype

        except Exception:  # pragma: no cover
            print(f"Failed to process entity {k}, {v}")
            raise

    # Render the output
    generate_types(
        output_path,
        models=models,
        non_model_types={},
        remap=remap,
        unpack_enum_values=False,
    )


@app.command("pick")
def run_pick(
    *,
    fields: list[str] = typer.Option(),
    include: list[str] = typer.Option(),
    include_mode: IncludeMode = IncludeModeEnum.RESTRICT,
    input_path: InputPath,
    output_path: OutputPath = Path(".") / "pick.generated.py",
    type_suffix: str = typer.Option(
        "",
        "--type-suffix",
        help="A suffix to use for producing the names of the generated types.",
    ),
):
    """Select the provided fields from Pydantic models."""
    collection = collect_types_from_module(
        input_path,
        include=include,
        include_mode=include_mode,
    )

    collection.echo_results()

    _fields = set(fields)

    # Filter & rename the collected types
    remap: dict[str, str] = {
        k: k + type_suffix
        for k, v in collection.entities.items()
        if isinstance(v, type) and issubclass(v, BaseModel)
    }
    models: dict[str, type[BaseModel]] = {}

    for k, v in collection.entities.items():
        if not (isinstance(v, type) and issubclass(v, BaseModel)):  # pragma: no cover
            continue

        try:
            tname = remap[k]
            ttype = pick(v, fields=_fields)
            models[tname] = ttype

        except Exception:  # pragma: no cover
            print(f"Failed to process entity {k}, {v}")
            raise

    # Render the output
    generate_types(
        output_path,
        models=models,
        non_model_types={},
        remap=remap,
        unpack_enum_values=False,
    )


@app.command("require")
def run_require(
    *,
    all_fields: bool = typer.Option(
        False,
        "--all-fields",
        help="If all fields should be made required, rather than specifying them by name with `--fields`.",
    ),
    fields: list[str] = typer.Option([]),
    include: list[str] = typer.Option(),
    include_mode: IncludeMode = IncludeModeEnum.RESTRICT,
    input_path: InputPath,
    output_path: OutputPath = Path(".") / "require.generated.py",
    type_suffix: str = typer.Option(
        "",
        "--type-suffix",
        help="A suffix to use for producing the names of the generated types.",
    ),
):
    """Remove the provided fields from Pydantic models."""
    if all_fields and len(fields):
        raise ValueError(
            "Cannot set --all-fields and --fields together - at most one must be set."
        )

    collection = collect_types_from_module(
        input_path,
        include=include,
        include_mode=include_mode,
    )

    collection.echo_results()

    _fields: Literal["*"] | set[str] = "*" if all_fields else set(fields)

    # Filter & rename the collected types
    remap: dict[str, str] = {
        k: k + type_suffix
        for k, v in collection.entities.items()
        if isinstance(v, type) and issubclass(v, BaseModel)
    }
    models: dict[str, type[BaseModel]] = {}

    for k, v in collection.entities.items():
        if not (isinstance(v, type) and issubclass(v, BaseModel)):  # pragma: no cover
            continue

        try:
            tname = remap[k]
            ttype = require(v, fields=_fields)
            models[tname] = ttype

        except Exception:  # pragma: no cover
            print(f"Failed to process entity {k}, {v}")
            raise

    # Render the output
    generate_types(
        output_path,
        models=models,
        non_model_types={},
        remap=remap,
        unpack_enum_values=False,
    )
