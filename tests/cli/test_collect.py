from pathlib import Path

from pytest import mark

from type_operators.cli.collect import collect_types_from_module
from type_operators.cli.options import IncludeModeEnum


@mark.parametrize(
    "include, include_mode, expected_entities, expected_exclusions",
    [
        ([], IncludeModeEnum.EXTEND, {"SampleAlias"}, ["SomeType", "somevar"]),
        ([], IncludeModeEnum.RESTRICT, {"SampleAlias"}, ["SomeType", "somevar"]),
        (
            ["SomeType"],
            IncludeModeEnum.EXTEND,
            {"SampleAlias", "SomeType"},
            ["somevar"],
        ),
        (
            ["SomeType"],
            IncludeModeEnum.RESTRICT,
            {"SomeType"},
            ["SampleAlias", "somevar"],
        ),
        (
            ["UnknownType"],
            IncludeModeEnum.EXTEND,
            {"SampleAlias"},
            ["SomeType", "somevar"],
        ),
        (
            ["UnknownType"],
            IncludeModeEnum.RESTRICT,
            set(),
            ["SampleAlias", "SomeType", "somevar"],
        ),
    ],
)
def test_collect_types_from_module(
    monkeypatch,
    tmp_path,
    include,
    include_mode,
    expected_entities,
    expected_exclusions,
):
    module_path = Path(tmp_path / "input.py")
    with module_path.open("w") as file:
        file.writelines(
            ["type SampleAlias = str\n", "SomeType = int\n", "somevar = 42"]
        )

    monkeypatch.syspath_prepend(str(module_path))
    collection = collect_types_from_module(
        module_path, include=include, include_mode=include_mode
    )

    assert collection.entities.keys() == expected_entities
    assert collection.excluded == expected_exclusions

    if "SampleAlias" in expected_entities:
        testalias = collection.entities["SampleAlias"]
        assert testalias.__name__ == "SampleAlias"
        assert testalias.__value__ is str
    if "SomeType" in expected_entities:
        testtype = collection.entities["SomeType"]
        assert testtype is int


@mark.parametrize(
    "include, include_mode, expected_entities, expected_exclusions",
    [
        ([], IncludeModeEnum.EXTEND, set(), []),
        ([], IncludeModeEnum.RESTRICT, set(), []),
        (["_PrivateAlias"], IncludeModeEnum.EXTEND, {"_PrivateAlias"}, []),
        (["_PrivateAlias"], IncludeModeEnum.RESTRICT, {"_PrivateAlias"}, []),
    ],
)
def test_collect_types_from_module_ignores_private_members_unless_requested(
    monkeypatch,
    tmp_path,
    include,
    include_mode,
    expected_entities,
    expected_exclusions,
):
    module_path = Path(tmp_path / "input.py")

    with module_path.open("w") as file:
        file.write("type _PrivateAlias = str")

    monkeypatch.syspath_prepend(str(module_path))
    collection = collect_types_from_module(
        module_path, include=include, include_mode=include_mode
    )

    assert collection.entities.keys() == expected_entities
    assert collection.excluded == expected_exclusions
