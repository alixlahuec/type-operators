from copy import deepcopy
from enum import Enum
from types import UnionType
from typing import (
    Annotated,
    Any,
    Literal,
    NotRequired,
    TypeAliasType,
    TypedDict,
    Union,
    Unpack,
    get_args,
    get_origin,
)

from pydantic import BaseModel, Field, RootModel, create_model
from pydantic.fields import FieldInfo

from type_operators.types import TType, TTypeFlat
from type_operators.utils import flatten_type, get_enum_base, get_literal_bases


def loosen_pydantic_field(
    field_info: FieldInfo, *, loosen_field_type=True
) -> tuple[Any, Any]:
    """Expand the provided Pydantic field into a looser version of itself.

    If loosen_field_type is True, this will relax the type annotation (see `loosen_type`).
    Otherwise, this simply makes the field nullable and optional.
    """
    field_def = field_info.asdict()
    type_annotation = field_def["annotation"]

    # Transform Field attributes
    stripped_field_attributes = deepcopy(field_def["attributes"])
    fields_to_strip = ["default_factory", "discriminator"]
    for fname in fields_to_strip:
        stripped_field_attributes.pop(fname, None)

    newtype = (
        loosen_type(type_annotation, include_null=True)
        if loosen_field_type
        else Union[type_annotation, None]
    )

    return (
        # https://pydantic.dev/docs/validation/dev/examples/dynamic_models/
        Annotated[
            newtype,
            Field(**stripped_field_attributes),
        ],
        None,
    )


def loosen_pydantic_model(
    t: type[BaseModel],
    *,
    fields: set[str] | Literal["*"] = "*",
    flatten_to_dict: bool = False,
) -> type:
    """Expand the provided Pydantic model into a looser version of itself.

    If flatten_to_dict is True, this simply returns the `dict[str, Any]` type.
    Otherwise, this loosens the specified fields on the model (see `loosen_pydantic_field`).
    """
    if flatten_to_dict:
        return dict[str, Any]

    final_fields = dict[str, tuple[Any, Any]]()

    for field_key, field_info in t.model_fields.items():
        if isinstance(fields, set) and field_key not in fields:
            final_fields[field_key] = (field_info.annotation, field_info)
            continue

        final_fields[field_key] = loosen_pydantic_field(field_info)

    return create_model(t.__name__, **final_fields)  # type: ignore[call-overload]


class LoosenTypeKwargs(TypedDict):
    include_null: NotRequired[bool]
    strip_pydantic_models: NotRequired[bool]


DEFAULT_LOOSEN_OPTIONS = LoosenTypeKwargs(
    include_null=False, strip_pydantic_models=False
)


def loosen_type(raw_type: TType, **kwargs: Unpack[LoosenTypeKwargs]) -> UnionType:
    """Expand the provided type into a looser version of itself.

    If include_null is True, this makes the loosened type optional.
    Otherwise, this returns simply the loosened type.

    If strip_pydantic_models is True, this replaces all Pydantic models by a bare `dict` type.
    Otherwise, this merges Pydantic models into a new Pydantic model.
    """
    OPTIONS = DEFAULT_LOOSEN_OPTIONS | kwargs

    final_types: set[TTypeFlat] = set()

    for t in flatten_type(raw_type):
        if t is type(None):
            final_types.add(type(None))
            continue

        if isinstance(t, TypeAliasType):
            targs = flatten_type(loosen_type(t.__value__, **kwargs))
            final_types.update(targs)
            continue

        if isinstance(t, type) and issubclass(t, Enum):
            final_types.add(get_enum_base(t))
            continue

        if isinstance(t, type) and issubclass(t, BaseModel):
            if issubclass(t, RootModel):
                troot = flatten_type(
                    loosen_type(t.model_fields["root"].annotation, **kwargs)
                )
                final_types.update(troot)
            else:
                final_types.add(
                    loosen_pydantic_model(
                        t, flatten_to_dict=OPTIONS["strip_pydantic_models"]
                    )
                )

            continue

        type_origin = get_origin(t)

        if type_origin is Literal:
            final_types.update(get_literal_bases(t))
            continue

        if type_origin is Annotated:
            targs = flatten_type(loosen_type(get_args(t)[0], **kwargs))
            final_types.update(targs)
            continue

        # Process complex types
        if type_origin in {dict, list, tuple}:
            targs_ = [
                loosen_type(a, **OPTIONS | {"include_null": False}) for a in get_args(t)
            ]
            final_types.add(type_origin[*targs_])
            continue

        final_types.add(t)

    if OPTIONS["include_null"]:
        final_types.add(type(None))

    return Union[*final_types]  # type: ignore[return-value]
