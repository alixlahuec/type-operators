from copy import deepcopy
from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field, create_model


def require(
    model: type[BaseModel], *, fields: set[str] | Literal["*"]
) -> type[BaseModel]:
    final_fields = dict[str, tuple[Any, Any]]()

    for field_key, field_info in model.model_fields.items():
        if isinstance(fields, set) and field_key not in fields:
            final_fields[field_key] = (field_info.annotation, field_info)
            continue

        field_def = field_info.asdict()
        type_annotation = field_def["annotation"]

        # Transform Field attributes
        stripped_field_attributes = deepcopy(field_def["attributes"])
        stripped_field_attributes.pop("default_factory", None)

        final_fields[field_key] = (
            # https://pydantic.dev/docs/validation/dev/examples/dynamic_models/
            Annotated[
                type_annotation,
                Field(**stripped_field_attributes),
            ],
            ...,
        )

    return create_model(  # type: ignore[call-overload]
        model.__name__, **dict(sorted(final_fields.items()))
    )
