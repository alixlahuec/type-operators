from pydantic import BaseModel, create_model


def omit(model: type[BaseModel], *, fields: set[str], name: str) -> type[BaseModel]:
    retained_fields = {
        field_key: (field_info.annotation, field_info)
        for field_key, field_info in model.model_fields.items()
        if field_key not in fields
    }

    return create_model(  # type: ignore[call-overload]
        name, **dict(sorted(retained_fields.items()))
    )
