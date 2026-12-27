from copy import deepcopy
from typing import Annotated, Any, Union

from pydantic import Field
from pydantic.fields import FieldInfo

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
        newtype = flatten_type(type_annotation)
        newtype.discard(type(None))
        type_annotation = Union[*newtype]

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
