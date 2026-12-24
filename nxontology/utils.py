from __future__ import annotations

import abc
import functools
import importlib.metadata
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TypeVar


class Freezable(abc.ABC):
    @property
    @abc.abstractmethod
    def frozen(self) -> bool:
        pass


T = TypeVar("T")
T_Freezable = TypeVar("T_Freezable", bound=Freezable)


def cache_on_frozen(func: Callable[[T_Freezable], T]) -> Callable[[T_Freezable], T]:
    """
    Decorate `func` such that if `self.frozen` is True,
    cache the property's value under the instance.
    `func` must be a method of a Freezable class.

    References:
    - https://stackoverflow.com/q/64882468/4651668
    """
    fname = func.__name__  # ty: ignore[missing-attribute]

    @functools.wraps(func)
    def wrapped(self: T_Freezable) -> T:
        if not self.frozen:
            return func(self)
        method_cache: dict[str, T]
        try:
            method_cache = getattr(self, "__method_cache")
        except AttributeError:
            method_cache = {}
            setattr(self, "__method_cache", method_cache)
        if fname not in method_cache:
            method_cache[fname] = func(self)
        return method_cache[fname]  # ty: ignore[unsound-return]

    # It would be convenient to `return property(wrapped)`.
    # But mypy looses track of the return type.
    # https://github.com/python/mypy/issues/8083
    return wrapped


def get_nxontology_version() -> str | None:
    # https://github.com/pypa/setuptools_scm/#retrieving-package-version-at-runtime
    try:
        return importlib.metadata.version("nxontology")
    except importlib.metadata.PackageNotFoundError:
        return None


def get_datetime_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()
