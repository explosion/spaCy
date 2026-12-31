import sys
from pathlib import Path
from typing import TYPE_CHECKING as _TYPE_CHECKING, Any, Dict, Iterable, Union

# set library-specific custom warning handling before doing anything else
from .errors import setup_default_warnings

setup_default_warnings()  # noqa: E402

# These are imported as part of the API
from thinc.api import Config, prefer_gpu, require_cpu, require_gpu  # noqa: F401

from . import (
    displacy,  # noqa: F401
    pipeline,  # noqa: F401
    util,
)
from .about import __version__  # noqa: F401
from .errors import Errors
from .glossary import explain  # noqa: F401
from .language import Language
from .pipeline.factories import register_factories
from .registrations import populate_registry

# Rebuild pydantic v2 schemas that use forward references to Language/Vocab
from .schemas import (  # noqa: F401
    ConfigSchema,
    ConfigSchemaInit,
    ConfigSchemaNlp,
    ConfigSchemaPretrain,
    ConfigSchemaTraining,
)
from .training import Example  # noqa: F401
from .util import logger, registry  # noqa: F401
from .vocab import Vocab

_rebuild_ns = {"Language": Language, "Vocab": Vocab, "Example": Example}
for _schema in (
    ConfigSchemaTraining,
    ConfigSchemaNlp,
    ConfigSchemaPretrain,
    ConfigSchemaInit,
    ConfigSchema,
):
    _schema.model_rebuild(_types_namespace=_rebuild_ns)  # type: ignore[attr-defined]

if sys.maxunicode == 65535:
    raise SystemError(Errors.E130)

# Registrations are made lazily so that spaCy's own modules can import each
# other without cycles. Once everything is imported, populate the registries
# and factories so that registry.<name>.get_all() lists spaCy's functions.
populate_registry()
register_factories()


def load(
    name: Union[str, Path],
    *,
    vocab: Union[Vocab, bool] = True,
    disable: Union[str, Iterable[str]] = util._DEFAULT_EMPTY_PIPES,
    enable: Union[str, Iterable[str]] = util._DEFAULT_EMPTY_PIPES,
    exclude: Union[str, Iterable[str]] = util._DEFAULT_EMPTY_PIPES,
    config: Union[Dict[str, Any], Config] = util.SimpleFrozenDict(),
) -> Language:
    """Load a spaCy model from an installed package or a local path.

    name (str): Package name or model path.
    vocab (Vocab): A Vocab object. If True, a vocab is created.
    disable (Union[str, Iterable[str]]): Name(s) of pipeline component(s) to disable. Disabled
        pipes will be loaded but they won't be run unless you explicitly
        enable them by calling nlp.enable_pipe.
    enable (Union[str, Iterable[str]]): Name(s) of pipeline component(s) to enable. All other
        pipes will be disabled (but can be enabled later using nlp.enable_pipe).
    exclude (Union[str, Iterable[str]]): Name(s) of pipeline component(s) to exclude. Excluded
        components won't be loaded.
    config (Dict[str, Any] / Config): Config overrides as nested dict or dict
        keyed by section values in dot notation.
    RETURNS (Language): The loaded nlp object.
    """
    return util.load_model(
        name,
        vocab=vocab,
        disable=disable,
        enable=enable,
        exclude=exclude,
        config=config,
    )


def blank(
    name: str,
    *,
    vocab: Union[Vocab, bool] = True,
    config: Union[Dict[str, Any], Config] = util.SimpleFrozenDict(),
    meta: Dict[str, Any] = util.SimpleFrozenDict(),
) -> Language:
    """Create a blank nlp object for a given language code.

    name (str): The language code, e.g. "en".
    vocab (Vocab): A Vocab object. If True, a vocab is created.
    config (Dict[str, Any] / Config): Optional config overrides.
    meta (Dict[str, Any]): Overrides for nlp.meta.
    RETURNS (Language): The nlp object.
    """
    LangClass = util.get_lang_class(name)
    # We should accept both dot notation and nested dict here for consistency
    config = util.dot_to_dict(config)
    return LangClass.from_config(config, vocab=vocab, meta=meta)


# Importing the CLI registers every command, even for library-only users.
if _TYPE_CHECKING:
    from . import cli as cli
    from .cli.info import info as info


def __getattr__(name: str) -> Any:
    if name in ("cli", "info"):
        from .cli.info import info

        globals()["info"] = info
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | {"cli", "info"})


__all__ = [name for name in __dir__() if not name.startswith("_")]
