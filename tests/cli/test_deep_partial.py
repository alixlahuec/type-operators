from inspect import isclass
from typing import Union
from unittest.mock import patch

from pydantic import BaseModel

from type_operators.cli.deep_partial import deep_partial


def test_deep_partial():
    with patch("type_operators.cli.deep_partial.loosen_type") as mock_loosen_type:
        res = deep_partial(str, merge_pydantic_models=False)
        assert res == mock_loosen_type.return_value


def test_deep_partial_with_merge_pydantic_models():
    class Model1(BaseModel):
        field1: int

    class Model2(BaseModel):
        field2: int

    union_type = Union[Model1, Model2]
    res = deep_partial(union_type, merge_pydantic_models=True)  # type: ignore[arg-type]
    assert isclass(res)
    assert issubclass(res, BaseModel)
