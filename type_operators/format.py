from enum import Enum
from functools import partial
from types import UnionType
from typing import (
    Annotated,
    Any,
    Literal,
    TypeAliasType,
    Union,
    get_args,
    get_origin,
)

from pydantic import RootModel

from type_operators.types import TType
from type_operators.utils import pascalize, quote_string, sort_types


def format_enum(enum_type: Enum, *, as_alias: bool, use_raw_value: bool) -> str:
    enum_class_name = enum_type.__class__.__name__
    enum_member_name = enum_type.name
    enum_member_value = enum_type.value

    if use_raw_value:
        return format_python_value(
            enum_member_value, as_alias=as_alias, unpack_enum_values=use_raw_value
        )

    if as_alias:
        ename = (
            str(enum_member_value)
            if use_raw_value
            else f"{enum_class_name} {enum_member_name}"
        )
        return pascalize(ename)

    return str(enum_type)


def format_literal(
    literal_type: type | UnionType, *, as_alias: bool, unpack_enum_values: bool = True
) -> str:
    """Prepares a string representation of a literal type.

    If as_alias is True, this returns a humanized name string.
    Otherwise, this returns the Pythonic definition of the literal as a string.
    """
    values = get_args(literal_type)

    if as_alias:
        aliased_values = "Or".join(
            format_python_value(
                v, as_alias=as_alias, unpack_enum_values=unpack_enum_values
            )
            for v in values
        )

        return f"Literal{aliased_values}"

    printed_values = [
        format_python_value(v, as_alias=as_alias, unpack_enum_values=unpack_enum_values)
        for v in values
    ]

    return f"Literal[{', '.join(printed_values)}]"


def format_python_value(v: Any, *, as_alias: bool, unpack_enum_values: bool) -> str:
    """Prepares a string representation of a concrete Python value.

    If as_alias is True, this returns a humanized name string.
    Otherwise, this returns the Pythonic definition of the value as a string.

    If unpack_enum_values is True, this uses the concrete value of the enum member.
    Otherwise, this uses the enum member.
    """
    if isinstance(v, Enum):
        return format_enum(v, as_alias=as_alias, use_raw_value=unpack_enum_values)

    if isinstance(v, str) and not as_alias:
        return quote_string(v)

    if as_alias:
        return pascalize(str(v))

    return str(v)


def format_type(
    t: TType,
    *,
    as_alias: bool = True,
    remap: dict[str, str] | None = None,
    unpack_enum_values: bool = True,
    unpack_root_models: bool = True,
    unpack_type_aliases: bool = True,
) -> str:
    """Prepares a string representation of a type annotation.

    If as_alias is True, this returns a humanized name string.
    Otherwise, this returns the Pythonic definition of the annotation as a string.

    If unpack_enum_values is True, this uses the concrete value of enum members.
    Otherwise, this uses enum members.

    If unpack_root_models is True, this uses the type annotation of root models.
    Otherwise, this uses root models.

    If unpack_type_aliases is True, this uses the concrete value of type aliases.
    Otherwise, this uses type aliases.
    """
    if t is type(None) or t is None:
        return "None"

    symbols_to_remap = remap or {}
    raw_name = getattr(t, "__name__", str(t))
    dformat = partial(
        format_type,
        as_alias=as_alias,
        remap=symbols_to_remap,
        unpack_enum_values=unpack_enum_values,
    )

    if raw_name in symbols_to_remap:
        return symbols_to_remap[raw_name]

    if isinstance(t, Enum):
        return format_enum(t, as_alias=as_alias, use_raw_value=unpack_enum_values)

    if isinstance(t, TypeAliasType) and unpack_type_aliases:
        return dformat(t.__value__)

    if isinstance(t, type) and issubclass(t, RootModel) and unpack_root_models:
        rtype = dformat(t.model_fields["root"].annotation)
        if as_alias:
            return f"RootModel{rtype}"
        else:
            return rtype

    type_origin = get_origin(t)

    if type_origin is None or isinstance(t, TypeAliasType):
        return pascalize(raw_name) if as_alias else raw_name

    type_args = get_args(t)

    unsorted_args = [dformat(arg) for arg in type_args]
    sorted_args = [dformat(arg) for arg in sort_types(set(type_args))]

    if type_origin in {dict, list, tuple}:
        if as_alias:
            return pascalize(" ".join([type_origin.__name__, *unsorted_args]))
        else:
            return f"{type_origin.__name__}[{', '.join(unsorted_args)}]"

    if type_origin is Annotated:
        return dformat(get_args(t)[0])

    if type_origin is Literal:
        return format_literal(
            t, as_alias=as_alias, unpack_enum_values=unpack_enum_values
        )

    if type_origin in {Union, UnionType, type(Union)}:
        return f"Union{''.join(sorted_args)}" if as_alias else " | ".join(sorted_args)

    raise NotImplementedError(  # pragma: no cover
        f"Type origin `{type_origin}` not currently supported, cannot format type `{t}`"
    )
