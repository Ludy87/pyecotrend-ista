"""Dictionary and JSON conversion for the consumption dataclasses."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import MISSING, asdict, dataclass, fields
from functools import cache
import json
from types import UnionType
from typing import Any, Self, get_args, get_origin, get_type_hints


@cache
def _field_types(model: type) -> dict[str, Any]:
    return get_type_hints(model)


@dataclass
class JsonDataclass:
    """Convert the project's dataclasses without external schema machinery."""

    @classmethod
    def from_dict(cls, data: Mapping[str, Any], *, infer_missing: bool = False) -> Self:
        """Decode known fields, letting the constructor supply defaults."""
        types = _field_types(cls)
        values = {}
        for field in fields(cls):
            if not field.init:
                continue
            if field.name in data:
                values[field.name] = _decode(types[field.name], data[field.name], infer_missing)
            elif infer_missing and field.default is MISSING and field.default_factory is MISSING:
                values[field.name] = None
        return cls(**values)

    def to_dict(self, encode_json: bool = False) -> dict[str, Any]:
        """Return a recursive dictionary of JSON-compatible values."""
        # All supported model fields are already JSON-compatible.
        return asdict(self)

    @classmethod
    def from_json(cls, data: str | bytes, *, infer_missing: bool = False, **kwargs: Any) -> Self:
        """Decode a JSON object into a model."""
        return cls.from_dict(json.loads(data, **kwargs), infer_missing=infer_missing)

    def to_json(self, **kwargs: Any) -> str:
        """Encode a model as JSON."""
        return json.dumps(self.to_dict(), **kwargs)


def _decode(annotation: Any, value: Any, infer_missing: bool) -> Any:
    if value is None:
        return None

    origin = get_origin(annotation)
    if origin is UnionType:
        inner_type, _ = get_args(annotation)
        return _decode(inner_type, value, infer_missing)
    if origin is list:
        (item_type,) = get_args(annotation)
        return [_decode(item_type, item, infer_missing) for item in value]
    if origin is dict:
        key_type, item_type = get_args(annotation)
        return {_decode(key_type, key, infer_missing): _decode(item_type, item, infer_missing) for key, item in value.items()}
    if isinstance(annotation, type) and issubclass(annotation, JsonDataclass) and isinstance(value, Mapping):
        return annotation.from_dict(value, infer_missing=infer_missing)
    if annotation in (str, int, float, bool) and not isinstance(value, annotation):
        return annotation(value)
    return value
