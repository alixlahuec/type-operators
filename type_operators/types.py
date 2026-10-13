from types import UnionType
from typing import TypeAliasType

TTypeFlat = type | TypeAliasType
TTypeFlatOptional = TTypeFlat | None
TType = TTypeFlatOptional | UnionType
