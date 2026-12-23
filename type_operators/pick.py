from pydantic import BaseModel, create_model


def pick(model: type[BaseModel], *, fields: set[str]) -> type[BaseModel]:
    if len(fields) < 1:
        raise ValueError("At least 1 field name must be passed to pick")

    if fields.isdisjoint(model.model_fields.keys()):
        raise ValueError(
            f"Cannot pick fields: {','.join(fields)} from {model.__name__}. At least one of the provided fields must exist on the model."
        )

    retained_fields = {
        field_key: (field_info.annotation, field_info)
        for field_key, field_info in model.model_fields.items()
        if field_key in fields
    }

    return create_model(  # type: ignore[call-overload]
        model.__name__, **dict(sorted(retained_fields.items()))
    )
