from enum import Enum
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader
from pydantic_core import PydanticUndefinedType

from type_operators.format import format_enum
from type_operators.utils import quote_string

TYPES_TEMPLATE_NAME = "types.py.jinja2"


def load_templates_environment() -> Environment:  # pragma: no cover
    templates_dir_path = Path(__file__).parent / "templates"
    return Environment(
        loader=FileSystemLoader([templates_dir_path]),
        lstrip_blocks=True,
        trim_blocks=True,
    )


def print_pydantic_field_default(default: Any, *, unpack_enum_values=False) -> str:
    if isinstance(default, Enum):
        return format_enum(default, as_alias=False, use_raw_value=unpack_enum_values)

    if isinstance(default, str):
        return quote_string(default)

    if isinstance(default, PydanticUndefinedType):
        return "..."

    return str(default)
