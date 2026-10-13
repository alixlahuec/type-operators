from types import UnionType
from typing import TypeAliasType

import typer

from type_operators import loosen_type, merge_types
from type_operators.utils import flatten_type

app = typer.Typer()


def deep_partial(
    t: type | TypeAliasType | UnionType, *, merge_pydantic_models: bool
) -> UnionType:
    """Transform the provided type into a looser version of itself."""
    ttype = loosen_type(t)

    if not merge_pydantic_models:
        return ttype

    targs = flatten_type(ttype)
    itype = ttype if len(targs) < 2 else merge_types(targs)[1]
    # Relax the result in case we generated a merged model
    return deep_partial(itype, merge_pydantic_models=False)
