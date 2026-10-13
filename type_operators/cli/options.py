from enum import Enum
from pathlib import Path
from typing import Annotated

import typer


class IncludeModeEnum(str, Enum):
    EXTEND = "extend"
    RESTRICT = "restrict"


Include = Annotated[
    list[str],
    typer.Option(
        ...,
        "--include",
        help="A list of types to force-include in the code generation process.",
    ),
]

IncludeMode = Annotated[
    IncludeModeEnum,
    typer.Option(
        ...,
        "--include-mode",
        help=(
            "If the --include parameter should restrict code generation to the provided type(s), "
            "or include the provided type(s) in addition to auto-detected exports."
        ),
    ),
]

InputPath = Annotated[
    Path,
    typer.Option(
        ...,
        "--input",
        help="The path to the Python module where the types are located.",
        dir_okay=False,
        file_okay=True,
        readable=True,
    ),
]

OutputPath = Annotated[
    Path,
    typer.Option(
        ...,
        "--output",
        help="The path where the types should be generated.",
        dir_okay=False,
        file_okay=True,
        writable=True,
    ),
]
