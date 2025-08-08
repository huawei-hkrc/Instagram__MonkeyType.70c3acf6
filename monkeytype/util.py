# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the BSD-style license found in the
# LICENSE file in the root directory of this source tree.
import importlib
import inspect
import re
import types
from typing import Any, Callable, Optional

from monkeytype.compat import cached_property
from monkeytype.exceptions import InvalidTypeError, NameLookupError


def get_func_fqname(func: Callable[..., Any]) -> str:
    """Return the fully qualified function name."""
    return func.__module__ + "." + func.__qualname__


def get_func_in_module(module: str, qualname: str) -> Callable[..., Any]:
    func = get_name_in_module(module, qualname)
    func = inspect.unwrap(func)
    if isinstance(func, types.MethodType):
        func = func.__func__
    elif isinstance(func, property):
        if func.fget is None:
            if (func.fset is not None) or (func.fdel is not None):
                func = func.fset if func.fset is not None else func.fdel
            else:
                raise InvalidTypeError(f"Property {module}.{qualname} is missing both getter and setter/deleter.")
    elif isinstance(func, cached_property):
        func = func.func
    elif not isinstance(func, (types.FunctionType, types.BuiltinFunctionType, types.MethodType)):
        raise InvalidTypeError(
            f"{module}.{qualname} is of type '{type(func)}', not function."
        )
    return func


def get_name_in_module(
    module: str,
    qualname: str,
    attr_getter: Optional[Callable[[Any, str], Any]] = None,
) -> Any:
    """Return the python object specified by qualname in module.

    Raises:
        NameLookupError if the module/qualname cannot be retrieved.
    """
    if attr_getter is None:
        attr_getter = getattr
    try:
        obj = importlib.import_module(module)
    except ModuleNotFoundError:
        raise NameLookupError("No module named '%s'" % (module,))
    walked = []
    for part in qualname.split("."):
        walked.append(part)
        try:
            obj = attr_getter(obj, part)
        except AttributeError:
            raise NameLookupError(
                "Module '%s' has no attribute '%s'" % (module, ".".join(walked))
            )
    return obj


def pascal_case(s: str) -> str:
    return "".join(
        a[0].upper() + a[1:] for a in re.split("([^a-zA-Z0-9])", s) if a.isalnum()
    )
