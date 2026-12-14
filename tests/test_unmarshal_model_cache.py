import ast
import os
import pathlib
import subprocess
import sys
from typing import Annotated, Any, Callable, Dict, List, Optional, Tuple, Union

import pydantic
import pytest
from pydantic import ConfigDict

from mistralai.client import models
from mistralai.client._hooks import unmarshal_model_cache
from mistralai.client.types.basemodel import OptionalNullable
from mistralai.client.utils import serializers

CONFIG = ConfigDict(populate_by_name=True, arbitrary_types_allowed=True)


@pytest.fixture
def builds(monkeypatch):
    """Records each model pydantic actually builds, with the cache installed and empty."""
    built: list = []

    def counting_create_model(model_name, /, **fields):
        body = fields.get("body")
        built.append((model_name, body[0] if isinstance(body, tuple) else body))
        # pydantic's default: the module of whoever called create_model.
        fields.setdefault("__module__", sys._getframe(1).f_globals["__name__"])
        return pydantic.create_model(model_name, **fields)

    monkeypatch.setattr(unmarshal_model_cache, "create_model", counting_create_model)
    monkeypatch.setattr(serializers, "create_model", serializers.create_model)
    unmarshal_model_cache._build_model.cache_clear()
    unmarshal_model_cache.install()
    yield built
    unmarshal_model_cache._build_model.cache_clear()


def test_importing_the_sdk_installs_the_cache():
    # A fresh interpreter: this one imported mistralai.client long ago.
    check = (
        "import mistralai.client\n"
        "from mistralai.client._hooks import unmarshal_model_cache as cache\n"
        "from mistralai.client.utils import serializers\n"
        "assert serializers.create_model is cache.cached_create_model\n"
        "cache.install()\n"
        "assert serializers.create_model is cache.cached_create_model\n"
    )
    run = subprocess.run(
        [sys.executable, "-c", check],
        env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
        capture_output=True,
        text=True,
    )

    assert run.returncode == 0, run.stderr


UPDATE_THE_HOOK = (
    "serializers no longer calls create_model(name, body=(typ, default), __config__=...) "
    "as _hooks/unmarshal_model_cache.py expects: update cached_create_model there"
)


def test_same_type_builds_the_model_once(builds):
    # The guard for regenerations: the cache takes exactly the call serializers
    # makes, so a changed call raises TypeError here before anywhere else.
    try:
        first = serializers.unmarshal_json('{"id": "1", "name": "a"}', models.Prompt)
        second = serializers.unmarshal({"id": "2", "name": "b"}, models.Prompt)
        sent = [serializers.marshal_json(m, models.Prompt) for m in (first, second)]
    except TypeError as e:
        pytest.fail(f"{UPDATE_THE_HOOK} ({e})")

    assert builds == [
        ("Unmarshaller", models.Prompt),
        ("Marshaller", models.Prompt),
    ], UPDATE_THE_HOOK
    assert (first.id, second.id) == ("1", "2")
    assert sent == ['{"id":"1","name":"a"}', '{"id":"2","name":"b"}']


@pytest.mark.parametrize(
    ("make_type", "val", "expected"),
    [
        # What chat.complete passes for `metadata` and `stop`: each subscript of
        # OptionalNullable, a TypeAliasType, is a new object.
        pytest.param(
            lambda: OptionalNullable[Dict[str, Any]], {"k": 1}, {"k": 1}, id="metadata"
        ),
        pytest.param(
            lambda: OptionalNullable[models.ChatCompletionRequestStop],
            ["\n"],
            ["\n"],
            id="stop",
        ),
        pytest.param(lambda: list[int], ["1"], [1], id="list[int]"),
        # A new object on every subscript from Python 3.14.
        pytest.param(lambda: Union[_A, int], 1, 1, id="union"),
        # Its arguments hold a list, a new one on every get_args().
        pytest.param(lambda: Callable[[int], str], str, str, id="callable"),
    ],
)
def test_a_type_built_again_from_the_same_parts_reuses_the_model(
    builds, make_type, val, expected
):
    first, second = make_type(), make_type()

    assert serializers.unmarshal(val, first) == expected
    assert serializers.unmarshal(val, second) == expected

    assert builds == [("Unmarshaller", first)]


def test_same_type_with_another_config_builds_another_model(builds):
    serializers.create_model("Unmarshaller", body=(int, ...), __config__=CONFIG)
    serializers.create_model(
        "Unmarshaller", body=(int, ...), __config__=ConfigDict(populate_by_name=False)
    )
    serializers.create_model("Unmarshaller", body=(int, ...), __config__=CONFIG)

    assert builds == [("Unmarshaller", int), ("Unmarshaller", int)]


def test_different_types_do_not_share_a_model(builds):
    assert serializers.unmarshal("1", int) == 1
    assert serializers.unmarshal("1", str) == "1"
    assert serializers.unmarshal("2", int) == 2
    assert serializers.unmarshal([1], list[int]) == [1]
    assert serializers.unmarshal([1], set[int]) == {1}
    # Same origin (tuple), no arguments, yet different types.
    assert serializers.unmarshal([], tuple[()]) == ()
    assert serializers.unmarshal([1, 2], Tuple) == (1, 2)

    assert [typ for _, typ in builds] == [
        int,
        str,
        list[int],
        set[int],
        tuple[()],
        Tuple,
    ]


class _A(pydantic.BaseModel):
    a: int = 0


class _B(pydantic.BaseModel):
    b: int = 0


def test_equal_types_in_another_order_do_not_share_a_model(builds):
    # typing says these are equal, but pydantic picks the first member that fits.
    a_or_b, b_or_a = Union[_A, _B], Union[_B, _A]
    assert a_or_b == b_or_a

    assert isinstance(serializers.unmarshal({}, a_or_b), _A)
    assert isinstance(serializers.unmarshal({}, b_or_a), _B)

    assert builds == [("Unmarshaller", a_or_b), ("Unmarshaller", b_or_a)]


def test_unhashable_annotation_is_cached_too(builds):
    typ = Annotated[int, {"unhashable": "metadata"}]
    with pytest.raises(TypeError):
        hash(typ)

    assert serializers.unmarshal("3", typ) == 3
    assert serializers.unmarshal("4", typ) == 4

    assert builds == [("Unmarshaller", typ)]


def test_cache_drops_the_least_recently_used_type(builds):
    types = [
        Annotated[int, f"type {i}"]
        for i in range(unmarshal_model_cache.MAX_CACHED_TYPES + 1)
    ]
    for typ in types:
        serializers.unmarshal(1, typ)
    assert len(builds) == len(types)

    serializers.unmarshal(1, types[-1])
    assert len(builds) == len(types)
    serializers.unmarshal(1, types[0])
    assert len(builds) == len(types) + 1


def test_marshal_json_builds_its_model_once(builds):
    assert serializers.marshal_json(1, int) == "1"
    assert serializers.marshal_json(2, int) == "2"
    assert serializers.unmarshal("3", int) == 3

    assert builds == [("Marshaller", int), ("Unmarshaller", int)]


@pytest.mark.parametrize(
    ("val", "typ"),
    [
        pytest.param(1, int, id="int"),
        pytest.param(None, Optional[int], id="none"),
        pytest.param(models.Prompt(id="1", name="a"), models.Prompt, id="model"),
        pytest.param([{"a": 1}], List[Dict[str, Any]], id="list"),
    ],
)
def test_marshal_json_matches_the_uncached_model(monkeypatch, builds, val, typ):
    cached = [serializers.marshal_json(val, typ) for _ in range(2)]
    monkeypatch.setattr(serializers, "create_model", pydantic.create_model)

    assert cached == [serializers.marshal_json(val, typ)] * 2


def test_same_type_with_another_default_builds_another_model(builds):
    serializers.create_model("Unmarshaller", body=(int, ...), __config__=CONFIG)
    optional = serializers.create_model(
        "Unmarshaller", body=(int, None), __config__=CONFIG
    )

    assert len(builds) == 2
    assert optional().body is None


def test_another_argument_raises_type_error(builds):
    # What every decode would do if a regeneration passed create_model more.
    with pytest.raises(TypeError, match="__doc__"):
        serializers.create_model(
            "Unmarshaller", body=(int, ...), __config__=CONFIG, __doc__=None
        )


def test_marshal_json_resolves_string_annotations_as_before(monkeypatch, builds):
    cached = serializers.marshal_json([1], "List[int]")
    monkeypatch.setattr(serializers, "create_model", pydantic.create_model)

    assert cached == serializers.marshal_json([1], "List[int]") == "[1]"


CASES = [
    pytest.param(
        {"protocol": "brand_new", "x": 1},
        models.Connector,
        True,
        False,
        id="strict union",
    ),
    pytest.param(
        {"protocol": "brand_new", "x": 1},
        models.Connector,
        False,
        True,
        id="unknown union variant",
    ),
    pytest.param(
        ({"id": "1", "name": "a"},), List[models.Prompt], True, False, id="coerce"
    ),
    pytest.param(
        ({"id": "1", "name": "a"},), List[models.Prompt], False, False, id="no coerce"
    ),
    pytest.param(None, Optional[models.Prompt], True, False, id="none"),
    pytest.param({"name": "a"}, models.Prompt, False, True, id="invalid"),
    # Resolved in serializers' namespace, as when serializers builds the model.
    pytest.param(["1"], "List[int]", True, False, id="string annotation"),
]


def _outcome(val: Any, typ: Any, coerce: bool, allow_unknown: bool) -> str:
    try:
        return repr(
            serializers.unmarshal(
                val,
                typ,
                coerce_iterables=coerce,
                allow_unknown_union_variants=allow_unknown,
            )
        )
    except pydantic.ValidationError as e:
        return f"ValidationError: {e}"


@pytest.mark.parametrize(("val", "typ", "coerce", "allow_unknown"), CASES)
def test_results_match_the_uncached_model(
    monkeypatch, builds, val, typ, coerce, allow_unknown
):
    cached = [_outcome(val, typ, coerce, allow_unknown) for _ in range(2)]
    monkeypatch.setattr(serializers, "create_model", pydantic.create_model)
    uncached = _outcome(val, typ, coerce, allow_unknown)

    assert len(builds) == 1
    assert cached == [uncached, uncached]


PREVIEW_SERIALIZERS = (
    pathlib.Path(__file__).resolve().parents[2]
    / "client-python-preview/src/mistralai/client/utils/serializers.py"
)


def _function_source(path: pathlib.Path, name: str) -> str:
    source = path.read_text()
    (function,) = (
        node
        for node in ast.parse(source).body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )
    return ast.get_source_segment(source, function) or ""


@pytest.mark.skipif(
    not PREVIEW_SERIALIZERS.exists(),
    reason="client-python-preview is not next to this tree",
)
@pytest.mark.parametrize("name", ["unmarshal", "marshal_json"])
def test_preview_builds_its_models_the_same_way(name):
    # The preview copies these hooks but has no tests: the cache above only
    # covers it while its generated functions match these.
    assert _function_source(PREVIEW_SERIALIZERS, name) == _function_source(
        pathlib.Path(serializers.__file__), name
    ), (
        f"client-python-preview's serializers.{name} differs: check _hooks/unmarshal_model_cache.py"
    )
