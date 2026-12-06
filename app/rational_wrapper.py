"""Обёртки для вызова библиотек рациональных чисел из Python."""
import ctypes
from pathlib import Path

OP_ADD = 1
OP_SUBTRACT = 2
OP_MULTIPLY = 3
OP_DIVIDE = 4
OP_COMPARE = 5

LIBRARY_DIR = Path(__file__).resolve().parents[1] / "library"


class Rational(ctypes.Structure):
    _fields_ = [("numerator", ctypes.c_longlong),
                ("denominator", ctypes.c_longlong)]


class RationalOperands(ctypes.Structure):
    _fields_ = [("left", Rational), ("right", Rational)]


class RationalError(Exception):
    pass


def compare_text(value):
    if value < 0:
        return "Первое число меньше второго"
    if value > 0:
        return "Первое число больше второго"
    return "Числа равны"


def fraction_text(fraction):
    return f"{fraction.numerator}/{fraction.denominator}"


class BaseLibrary:
    """Общая часть: загрузка DLL и проверка кодов состояния."""

    dll_name = ""

    def __init__(self, path=None):
        if path is None:
            path = LIBRARY_DIR / self.dll_name
        if not Path(path).is_file():
            raise FileNotFoundError(
                f"Не найдена {self.dll_name}. Сначала соберите библиотеку.")
        self.lib = ctypes.CDLL(str(path))
        self.lib.rational_status_message.argtypes = (ctypes.c_int,)
        self.lib.rational_status_message.restype = ctypes.c_char_p
        self._setup()

    def _check(self, status):
        if status != 0:
            text = self.lib.rational_status_message(status).decode("utf-8")
            raise RationalError(text)


class StaticLibrary(BaseLibrary):
    """Вариант 1: дроби передаются и возвращаются по значению."""

    dll_name = "rational.dll"

    def _setup(self):
        lib = self.lib
        lib.rational_create.argtypes = (
            ctypes.c_longlong, ctypes.c_longlong, ctypes.POINTER(Rational))
        lib.rational_create.restype = ctypes.c_int
        for name in ("add", "subtract", "multiply", "divide"):
            func = getattr(lib, "rational_" + name)
            func.argtypes = (RationalOperands, ctypes.POINTER(Rational))
            func.restype = ctypes.c_int
        lib.rational_compare.argtypes = (
            RationalOperands, ctypes.POINTER(ctypes.c_int))
        lib.rational_compare.restype = ctypes.c_int
        self.functions = {OP_ADD: lib.rational_add,
                          OP_SUBTRACT: lib.rational_subtract,
                          OP_MULTIPLY: lib.rational_multiply,
                          OP_DIVIDE: lib.rational_divide}

    def calculate(self, n1, d1, n2, d2, operation):
        operands = RationalOperands()
        self._check(self.lib.rational_create(n1, d1, ctypes.byref(operands.left)))
        self._check(self.lib.rational_create(n2, d2, ctypes.byref(operands.right)))

        if operation == OP_COMPARE:
            cmp = ctypes.c_int()
            self._check(self.lib.rational_compare(operands, ctypes.byref(cmp)))
            return compare_text(cmp.value)

        result = Rational()
        self._check(self.functions[operation](operands, ctypes.byref(result)))
        return fraction_text(result)


class DynamicLibrary(BaseLibrary):
    """Вариант 2: дроби создаются в динамической памяти и освобождаются."""

    dll_name = "rational_dyn.dll"

    def _setup(self):
        lib = self.lib
        fraction_ptr = ctypes.POINTER(Rational)
        status_ptr = ctypes.POINTER(ctypes.c_int)
        lib.rational_create.argtypes = (
            ctypes.c_longlong, ctypes.c_longlong, status_ptr)
        lib.rational_create.restype = fraction_ptr
        for name in ("add", "subtract", "multiply", "divide"):
            func = getattr(lib, "rational_" + name)
            func.argtypes = (fraction_ptr, fraction_ptr, status_ptr)
            func.restype = fraction_ptr
        lib.rational_compare.argtypes = (
            fraction_ptr, fraction_ptr, ctypes.POINTER(ctypes.c_int))
        lib.rational_compare.restype = ctypes.c_int
        lib.rational_free.argtypes = (fraction_ptr,)
        lib.rational_free.restype = None
        self.functions = {OP_ADD: lib.rational_add,
                          OP_SUBTRACT: lib.rational_subtract,
                          OP_MULTIPLY: lib.rational_multiply,
                          OP_DIVIDE: lib.rational_divide}

    def _create(self, numerator, denominator):
        status = ctypes.c_int()
        fraction = self.lib.rational_create(
            numerator, denominator, ctypes.byref(status))
        self._check(status.value)
        return fraction

    def calculate(self, n1, d1, n2, d2, operation):
        left = right = result = None
        try:
            left = self._create(n1, d1)
            right = self._create(n2, d2)

            if operation == OP_COMPARE:
                cmp = ctypes.c_int()
                self._check(self.lib.rational_compare(left, right, ctypes.byref(cmp)))
                return compare_text(cmp.value)

            status = ctypes.c_int()
            result = self.functions[operation](left, right, ctypes.byref(status))
            self._check(status.value)
            return fraction_text(result.contents)
        finally:
            for fraction in (left, right, result):
                if fraction:
                    self.lib.rational_free(fraction)