from typing import Any, Literal

from pydantic import BaseModel, create_model

from type_operators.tighten import tighten_pydantic_field


def non_nullable(
    model: type[BaseModel], *, fields: set[str] | Literal["*"]
) -> type[BaseModel]:
    final_fields = dict[str, tuple[Any, Any]]()

    for field_key, field_info in model.model_fields.items():
        if isinstance(fields, set) and field_key not in fields:
            final_fields[field_key] = (field_info.annotation, field_info)
            continue

        final_fields[field_key] = tighten_pydantic_field(
            field_info, make_non_nullable=True
        )

    return create_model(  # type: ignore[call-overload]
        model.__name__, **dict(sorted(final_fields.items()))
    )
