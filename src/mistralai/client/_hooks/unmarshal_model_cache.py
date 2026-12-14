"""Builds the models that validate and serialize a value once per type, not once per call.

The generated ``utils.serializers`` calls pydantic's ``create_model`` on every call: ``unmarshal``
builds an ``Unmarshaller`` for every response, chat stream chunk, Workflows event-stream frame and
request argument it converts, and ``marshal_json`` a ``Marshaller`` for every request body. The
build costs more CPU than the validation itself. ``serializers.py`` is regenerated whole and has
no custom code region, so the cache lives here, in hand-written code that a regeneration keeps:
``install()``, run when ``mistralai.client`` is imported, swaps the ``create_model`` that
``serializers`` calls for one that reuses the model built for the same name, type, field default
and config.

``cached_create_model`` takes exactly the arguments ``serializers`` passes, ``(name, body=(typ,
default), __config__=...)``, with no fallback: this hook and the generated ``serializers.py`` ship in
the same wheel, so a regeneration that changes the call reaches users only through a pull request in
which every call raises ``TypeError`` and ``test_same_type_builds_the_model_once`` fails, saying to
update this module.

Each cached model keeps its type alive, so a caller passing ``utils.unmarshal`` a new model class
on every call keeps up to ``MAX_CACHED_TYPES`` of them in memory: tracemalloc counts 8.8 MiB for
512 two-field model classes and their models.
"""

import functools
from typing import Any, Tuple, cast

from pydantic import ConfigDict, create_model
from typing_extensions import get_args, get_origin

from mistralai.client.utils import serializers

MAX_CACHED_TYPES = 512
"""Distinct types whose model is kept; the least recently used is dropped past it."""


class _SameObject:
    """Matches only the very object it wraps: never an equal one, and unhashable ones work."""

    __slots__ = ("obj",)

    def __init__(self, obj: Any) -> None:
        self.obj = obj

    def __hash__(self) -> int:
        return id(self.obj)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _SameObject) and other.obj is self.obj


def _structure(typ: Any) -> Any:
    """``typ`` as its origin and arguments, in order, down to the objects it is built from.

    Subscripting can build a new object on each call (``OptionalNullable[X]``, ``list[X]``, and on
    Python 3.14 ``Union[X, Y]``), so two such objects match when they are built from the same
    objects in the same order. Type equality is not used: typing says ``Union[A, B] == Union[B, A]``
    while pydantic can pick a different member depending on the order.
    """
    if isinstance(typ, list):
        # A new list on every call, as in ``get_args(Callable[[int], str])``. ``list`` itself
        # tags it, so it never matches an origin-and-arguments pair.
        return (list, tuple(_structure(arg) for arg in typ))
    args = get_args(typ)
    if not args:
        # Includes the bare generics: ``Tuple`` and ``tuple[()]`` both have origin ``tuple``
        # and no arguments, yet validate differently.
        return _SameObject(typ)
    return (_SameObject(get_origin(typ)), tuple(_structure(arg) for arg in args))


class _TypeKey:
    """Cache key for a type, keeping the type the model is built from."""

    __slots__ = ("typ", "structure")

    def __init__(self, typ: Any) -> None:
        self.typ = typ
        self.structure = _structure(typ)

    def __hash__(self) -> int:
        return hash(self.structure)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _TypeKey) and other.structure == self.structure


@functools.lru_cache(maxsize=MAX_CACHED_TYPES)
def _build_model(
    model_name: str,
    typ: _TypeKey,
    default: _SameObject,
    config: Tuple[Tuple[str, Any], ...],
) -> Any:
    return create_model(
        model_name,
        body=(typ.typ, default.obj),
        __config__=cast(ConfigDict, dict(config)),
        # What pydantic picks when serializers calls it: string annotations resolve there.
        __module__=serializers.__name__,
    )


def cached_create_model(
    model_name: str, /, *, body: Tuple[Any, Any], __config__: ConfigDict
) -> Any:
    """Takes exactly the arguments ``serializers`` passes; see the module for why."""
    typ, default = body
    return _build_model(
        model_name,
        _TypeKey(typ),
        _SameObject(default),
        tuple(sorted(__config__.items())),
    )


def install() -> None:
    """Make ``serializers`` reuse its models per type. Calling it again does nothing."""
    serializers.create_model = cached_create_model  # type: ignore[assignment]
