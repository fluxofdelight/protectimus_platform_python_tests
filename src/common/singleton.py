from __future__ import annotations

from functools import wraps
from typing import Callable, Generic, TypeVar

T = TypeVar("T")


def singleton(*cls: Generic[T] | T, seal_init=True) -> Callable[[Generic[T]], T] | T:
    def singleton_wrapper(cls_: Generic[T]) -> T:
        cls_.__singleton_instance__ = None
        cls_.__singleton_new__ = cls_.__new__
        cls_.__singleton_init__ = cls_.__init__
        cls_.__singleton_sealed__ = None

        @wraps(cls_.__singleton_new__)
        def __new__(cls_, *args, **kwargs):
            instance = cls_.__singleton_instance__
            if instance is None or (type(instance) is not cls_):

                def instantiate():
                    if cls_.__singleton_new__ is object.__new__:
                        return object.__new__(cls_)
                    else:
                        return cls_.__singleton_new__(cls_, *args, **kwargs)

                instance = instantiate()
                cls_.__singleton_sealed__ = False
                cls_.__singleton_instance__ = instance
            return instance

        cls_.__new__ = __new__

        @wraps(cls_.__singleton_init__)
        def __init__(self, *args, **kwargs):
            if seal_init:
                if not cls_.__singleton_sealed__:
                    self.__singleton_init__(*args, **kwargs)
                    cls_.__singleton_sealed__ = True
            else:
                self.__singleton_init__(*args, **kwargs)

        cls_.__init__ = __init__

        return cls_

    return singleton_wrapper if len(cls) == 0 else singleton_wrapper(*cls)
