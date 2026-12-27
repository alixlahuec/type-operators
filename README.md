## type-operators

Utilities for transforming types and models.

### Operations

#### `loosen_type`

Relaxes a type into a more permissive version of itself.

```python
from enum import Enum

from pydantic import BaseModel
from type_operators import loosen_type


# Enums and Literals are loosened to their base(s)
class StringEnum(str, Enum):
    enum_member = "val"


type SampleString = Literal["some string value"]
type SampleValue = Literal["some string value", 41, False]

loosen_type(StringEnum)  # str
loosen_type(StringEnum, include_null=True)  # str | None
loosen_type(SampleString)  # str
loosen_type(SampleString, include_null=True)  # str | None
loosen_type(SampleValue)  # str | int | bool
loosen_type(SampleValue, include_null=True)  # str | int | bool | None


# Pydantic models are transformed into a new model by default
# The result is comparable to the Partial operator in Typescript, with recursion.
class SampleModel(BaseModel):
    str_prop: str
    int_prop: int


PermissiveSampleModel = loosen_type(SampleModel)
# class PermissiveSampleModel(BaseModel):
#   str_prop: str | None = None
#   int_prop: int | None = None
#
# Field annotations are carried forward.

# Pydantic models can also be simply replaced by a bare `dict`
loosen_type(SampleModel, strip_pydantic_models=True)  # dict[str, Any]
```

#### `merge_types`

Creates a lax union from a set of supported types. If the set only contains Pydantic models, the union is a Pydantic model - otherwise, it is a union type.

All Pydantic models in the set are merged into a single model:

- That model can be used to parse objects that match the shape of any of the original models, and everything in between.
- **Inheritance detection:** any fields defined in a shared parent model will be copied with no changes.
- Any fields defined in only one model will be copied with no changes except for the field's default value, which becomes `None`.

```python
from pydantic import BaseModel
from type_operators import merge_types

tname, SimpleUnion = merge_types({int, str})
assert tname == "UnionIntStr"
assert SimpleUnion == Union[int, str]


class Model1(BaseModel):
    type: str
    str_field: str


class Model2(BaseModel):
    type: str
    int_field: int


_, CombinedModel = merge_types({Model1, Model2})
# CombinedModel inherits from BaseModel
# Model1 shape is accepted
CombinedModel.model_validate({"type": "t1", "str_field": "str1"})
# Model2 shape is accepted
CombinedModel.model_validate({"type": "t2", "int_field": 111})
# Permutations are accepted
CombinedModel.model_validate({"type": "t3"})
```

#### `omit`

Derives a new Pydantic model from an existing one, with specific fields removed.

```python
from pydantic import BaseModel
from type_operators import omit


class SampleModel(BaseModel):
    str_prop: str
    int_prop: int


SampleModelWithoutIntProp = omit(SampleModel, fields={"int_prop"})
# class SampleModelWithoutIntProp(BaseModel):
#     str_prop: str
#
# Field annotations are carried forward.
```

#### `non_nullable`

Derives a new Pydantic model from an existing one, with specific fields being made non-nullable.

```python
from pydantic import BaseModel
from type_operators import non_nullable


class SampleModel(BaseModel):
    str_prop: str | None
    optional_str_prop: str = "some default value"
    nullable_optional_str_prop: str | None = None


SampleModelWithNonNullableFields = non_nullable(
    SampleModel, fields={"str_prop", "nullable_optional_str_prop"}
)
# class SampleModelWithNonNullableFields(BaseModel):
#     str_prop: str
#     optional_str_prop: str = "some default value"
#     nullable_optional_str_prop: str
#
# Field annotations are carried forward.
```

#### `pick`

Derives a new Pydantic model from an existing one, with specific fields retained.

```python
from pydantic import BaseModel
from type_operators import pick


class SampleModel(BaseModel):
    str_prop: str
    int_prop: int


SampleModelWithIntProp = pick(SampleModel, fields={"int_prop"})
# class SampleModelWithIntProp(BaseModel):
#     int_prop: int
#
# Field annotations are carried forward.
```

#### `require`

Derives a new Pydantic model from an existing one, with specific fields being stripped of any default values.

```python
from pydantic import BaseModel
from type_operators import require


class SampleModel(BaseModel):
    str_prop: str
    optional_str_prop: str = "some default value"


SampleModelWithStrictFields = require(SampleModel, fields={"optional_str_prop"})
# class SampleModelWithStrictFields(BaseModel):
#     str_prop: str
#     optional_str_prop: str
#
# Field annotations are carried forward.
```

### CLI

See [the CLI documentation](./type_operators/cli/README.md) for available commands and options, or use `uv run type_operators --help`.

### Supported types

- Primitives: `str`, `int`, `bool`, `float`, `list`, `dict`, `tuple`
- `Enum`
- `Literal`
- Pydantic: `BaseModel` and `RootModel`

### Supported containers

- `Annotated`
- Type aliases
- Unions
