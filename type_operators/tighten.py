from copy import deepcopy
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
from type_operators.utils import flatten_type


def tighten_pydantic_field(
    field_info: FieldInfo,
    *,
    make_required: bool = False,
    make_non_nullable: bool = False,
) -> tuple[Any, Any]:
    """Narrow the provided Pydantic field into a tighter version of itself.

    If make_required is True, this will make the field required.
    If tighten_type is True, this will make the field non-nullable. If the field
    previously defaulted to None, this also makes the field required to keep the field
    definition valid.
    """
    if not (make_required or make_non_nullable):
        raise ValueError(
            "At least one of make_required or make_non_nullable must be True."
        )

    field_def = field_info.asdict()
    type_annotation = field_def["annotation"]
    attributes = deepcopy(field_def["attributes"])

    if make_non_nullable:
        default = ... if field_info.default is None else field_info.default
        type_annotation = tighten_type(type_annotation)

    if make_required:
        default = ...
        attributes.pop("default_factory", None)

    return (
        # https://pydantic.dev/docs/validation/dev/examples/dynamic_models/
        Annotated[
            type_annotation,
            Field(**attributes),
        ],
        default,
    )


def tighten_pydantic_model(
    t: type[BaseModel],
    *,
    fields: set[str] | Literal["*"] = "*",
    strip_field_defaults: bool = False,
    tighten_field_types: bool = False,
) -> type:
    """Narrow the provided Pydantic model into a tighter version of itself.

    This tightens the specified fields on the model (see `tighten_pydantic_field`).
    """
    final_fields = dict[str, tuple[Any, Any]]()

    for field_key, field_info in t.model_fields.items():
        if isinstance(fields, set) and field_key not in fields:
            final_fields[field_key] = (field_info.annotation, field_info)
            continue

        final_fields[field_key] = tighten_pydantic_field(
            field_info,
            make_required=strip_field_defaults,
            make_non_nullable=tighten_field_types,
        )

    return create_model(t.__name__, **final_fields)  # type: ignore[call-overload]


class TightenTypeKwargs(TypedDict):
    strip_pydantic_defaults: NotRequired[bool]


DEFAULT_TIGHTEN_OPTIONS = TightenTypeKwargs(strip_pydantic_defaults=False)


def tighten_type(raw_type: TType, **kwargs: Unpack[TightenTypeKwargs]) -> UnionType:
    """Narrow the provided type into a tighter version of itself.

    This makes the provided type non-nullable, recursively: for Pydantic models, fields are
    made non-nullable.
    If strip_pydantic_defaults is True, this will also make Pydantic fields required.
    """
    OPTIONS = DEFAULT_TIGHTEN_OPTIONS | kwargs

    final_types: set[TTypeFlat] = set()

    for t in flatten_type(raw_type):
        if t is type(None):
            continue

        if isinstance(t, TypeAliasType):
            targs = flatten_type(tighten_type(t.__value__, **OPTIONS))
            final_types.update(targs)
            continue

        if isinstance(t, type) and issubclass(t, BaseModel):
            if issubclass(t, RootModel):
                troot = flatten_type(
                    tighten_type(t.model_fields["root"].annotation, **OPTIONS)
                )
                final_types.update(troot)
            else:
                final_types.add(
                    tighten_pydantic_model(
                        t,
                        strip_field_defaults=OPTIONS["strip_pydantic_defaults"],
                        tighten_field_types=True,
                    )
                )

            continue

        type_origin = get_origin(t)

        if type_origin is Annotated:
            targs = flatten_type(tighten_type(get_args(t)[0], **OPTIONS))
            final_types.update(targs)
            continue

        # Process complex types
        if type_origin in {dict, list, tuple}:
            targs_ = [tighten_type(a, **OPTIONS) for a in get_args(t)]
            final_types.add(type_origin[*targs_])
            continue

        final_types.add(t)

    return Union[*final_types]  # type: ignore[return-value]
