import re
from enum import Enum
from inspect import isclass
from types import UnionType
from typing import (
    Any,
    TypeAliasType,
    Union,
    get_args,
    get_origin,
)

from pydantic import BaseModel, RootModel

from type_operators.types import TType, TTypeFlat


def find_common_base_model(*model_types: type[BaseModel]) -> type[BaseModel] | None:
    """Finds the nearest common model inherited by a list of models, if any."""
    candidate_bases = [
        base
        for base in model_types[0].mro()
        if issubclass(base, BaseModel) and base is not BaseModel
    ]

    return next(
        (
            base
            for base in candidate_bases
            if all(base in mod.mro() for mod in model_types)
        ),
        None,
    )


def flatten_type(t: TType | None) -> set[TTypeFlat]:
    if t is None:
        return {type(None)}

    return (
        set(get_args(t)) if get_origin(t) in {Union, UnionType, type(Union)} else {t}  # type: ignore[arg-type]
    )


def get_enum_base(enum_type: type[Enum]) -> type:
    base = next(
        (b for b in enum_type.mro() if not issubclass(b, Enum) and b is not object),
        None,
    )

    if base is None:
        raise LookupError(
            f"Could not parse the base type for enum `{enum_type.__name__}`"
        )

    return base


def get_literal_bases(literal_type: type | UnionType) -> set[type]:
    arg_types = [type(arg) for arg in get_args(literal_type)]
    bases = [
        # Unpack enums into their base
        get_enum_base(t) if issubclass(t, Enum) else t
        for t in arg_types
    ]

    return set(bases)


def is_pydantic_subclass(symbol: Any) -> bool:
    return (
        isclass(symbol)
        and issubclass(symbol, BaseModel)
        and not (symbol is BaseModel or symbol is RootModel)
    )


def is_type_reference(symbol: Any) -> bool:
    return (
        isinstance(symbol, (TypeAliasType, UnionType))
        or (isclass(symbol) and issubclass(symbol, Enum) and not symbol is Enum)
        or hasattr(symbol, "__origin__")
    )


def pascalize(s: str) -> str:
    clean_segments = [re.sub(r"\W", "", seg) for seg in s.replace("_", " ").split(" ")]

    return "".join(seg[0].upper() + seg[1:] for seg in clean_segments if seg)


def quote_string(s: str) -> str:
    return f'"{s}"'


def sort_types(types: set[TType]) -> list[TType]:
    try:
        final_types = types.copy()
        final_types.remove(type(None))
        return [*sorted(final_types, key=str), type(None)]
    except KeyError:
        return sorted(types, key=str)
