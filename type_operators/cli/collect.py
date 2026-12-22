from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from type_operators.cli.options import IncludeModeEnum
from type_operators.utils import is_pydantic_subclass, is_type_reference


class CollectedModule(BaseModel):
    entities: dict[str, Any] = Field(default_factory=dict)
    excluded: list[str] = Field(default_factory=list)

    def echo_results(self) -> None:  # pragma: no cover
        print(f"✅ Successfully collected: {', '.join(self.entities.keys())}")

        if len(self.excluded) > 0:
            print(f"   Ignored: {', '.join(self.excluded)}")

    def exclude(self, name: str) -> None:
        self.entities.pop(name, None)
        self.excluded.append(name)

    def include(self, *, name: str, entity: type) -> None:
        self.entities[name] = entity


def collect_types_from_module(
    input_path: Path,
    *,
    include: list[str] = [],
    include_mode: IncludeModeEnum,
) -> CollectedModule:
    """Collect the desired types from the provided Python module."""
    spec = spec_from_file_location("target_path", input_path.resolve())
    if spec is None:  # pragma: no cover
        raise ValueError(f"Could not create spec from file: {input_path}")
    target_module = module_from_spec(spec)
    spec.loader.exec_module(target_module)  # type: ignore[union-attr]

    # Collect and process entities
    symbols_to_process = getattr(
        target_module,
        "__all__",
        [
            name
            for name in dir(target_module)
            # Skip internal symbols unless they were explicitly requested
            if not name.startswith("_") or name in include
        ],
    )

    output = CollectedModule()
    use_explicit_includes_only = (
        len(include) > 0 and include_mode == IncludeModeEnum.RESTRICT
    )

    for s in symbols_to_process:
        is_explicitly_included = s in include

        symbol = getattr(target_module, s)
        is_supported_type = is_type_reference(symbol) or is_pydantic_subclass(symbol)

        should_be_ignored = not is_explicitly_included and (
            use_explicit_includes_only or not is_supported_type
        )

        if should_be_ignored:
            output.exclude(s)
        else:
            output.include(name=s, entity=symbol)

    return output
