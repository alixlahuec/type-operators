from collections.abc import Mapping
from functools import partial
from pathlib import Path

from pydantic import BaseModel

from type_operators import format_type, loosen_type
from type_operators.codegen.utils import (
    TYPES_TEMPLATE_NAME,
    load_templates_environment,
    print_pydantic_field_default,
)
from type_operators.types import TType


def generate_types(
    output_path: Path,
    *,
    models: Mapping[str, type[BaseModel]],
    non_model_types: Mapping[str, TType],
    remap: dict[str, str],
    unpack_enum_values: bool = True,
) -> None:
    env = load_templates_environment()
    env.filters["loosen_type"] = loosen_type
    env.filters["print_pydantic_field_default"] = partial(
        print_pydantic_field_default, unpack_enum_values=unpack_enum_values
    )
    env.filters["print_type"] = partial(
        format_type, remap=remap, unpack_enum_values=unpack_enum_values
    )

    print("⏳ Generating output...")

    tpl = env.get_template(TYPES_TEMPLATE_NAME)
    output = tpl.render(models=models, non_model_types=non_model_types)

    with open(output_path.resolve(), "w") as fd:
        fd.write(output)

    print(f"✅ Types generated at {output_path}")
