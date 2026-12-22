from collections import defaultdict
from types import UnionType
from typing import Any, Union, overload

from pydantic import BaseModel, RootModel, create_model
from pydantic.fields import FieldInfo

from type_operators.format import format_type
from type_operators.loosen import loosen_pydantic_field
from type_operators.types import TTypeFlat
from type_operators.utils import (
    find_common_base_model,
    flatten_type,
)


def merge_types(
    types: set[TTypeFlat], *, name: str | None = None
) -> tuple[str, type[BaseModel] | UnionType]:
    members_count = len(types)
    if members_count < 2:
        raise ValueError("At least 2 types must be passed to merge_types")

    pydantic_models = {
        t
        for t in types
        if isinstance(t, type)
        and issubclass(t, BaseModel)
        and not issubclass(t, RootModel)
    }
    pydantic_models_count = len(pydantic_models)

    match pydantic_models_count:
        case 0 | 1:
            union_model: UnionType = Union[*types]  # type: ignore[assignment]
            union_name = name or format_type(union_model)
            return (union_name, union_model)

        case _:
            base = find_common_base_model(*pydantic_models)
            intersection_name = name or "".join(
                m.__name__ for m in sorted(pydantic_models, key=str)
            )
            intersection_model = (
                merge_models(intersection_name, models=pydantic_models)
                if base is None
                else merge_models(
                    intersection_name, models=pydantic_models, base_model=base
                )
            )

            if pydantic_models_count == members_count:
                return (intersection_name, intersection_model)

            non_pydantic_members = types.difference(pydantic_models)
            union_model = Union[intersection_model, *non_pydantic_members]  # type: ignore[assignment]
            union_name = name or format_type(union_model)

            return (union_name, union_model)


@overload
def merge_models[T: BaseModel](
    name: str, *, models: set[type[T]], base_model: type[T]
) -> type[T]: ...
@overload
def merge_models(
    name: str, *, models: set[type[BaseModel]], base_model: None = None
) -> type[BaseModel]: ...
def merge_models[T: BaseModel](
    name: str,
    *,
    models: set[type[T]],
    base_model: type[BaseModel] | None = None,
) -> type[BaseModel]:
    if len(models) < 2:
        raise ValueError("At least 2 models must be passed to merge_models")

    final_fields = dict[str, tuple[Any, Any]]()
    # If a base model was provided, its field definitions are always canonical.
    if base_model is not None:
        final_fields = {
            field_key: (field_info.annotation, field_info)
            for field_key, field_info in base_model.model_fields.items()
        }

    # Non-base fields need to be reconciled between models
    fields_to_process: defaultdict[str, list[FieldInfo]] = defaultdict(list)
    for mod in models:
        for field_key, field_info in mod.model_fields.items():
            if field_key in final_fields:
                continue

            fields_to_process[field_key].append(field_info)

    for field_key, field_info_list in fields_to_process.items():
        if len(field_info_list) == 1:
            final_fields[field_key] = loosen_pydantic_field(
                field_info_list[0], loosen_field_type=False
            )

        else:
            is_optional = any(not f.is_required() for f in field_info_list)
            type_annotations = {
                t for f in field_info_list for t in flatten_type(f.annotation)
            }

            # If the field is missing from any of the models, it is nullable and optional
            if len(field_info_list) < len(models):
                type_annotations.add(type(None))
                is_optional = True

            final_type = (
                merge_types(type_annotations)[1]
                if len(type_annotations) > 1
                else type_annotations.pop()
            )
            final_fields[field_key] = (
                final_type,
                None if is_optional else ...,
            )

    return create_model(  # type: ignore[call-overload]
        name, **dict(sorted(final_fields.items()))
    )
