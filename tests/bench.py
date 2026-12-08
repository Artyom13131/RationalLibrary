import sys
import time

sys.path.insert(0, r"C:\lab\RationalLibrary\app")
from rational_wrapper import (StaticLibrary, DynamicLibrary,
                              OP_ADD, OP_SUBTRACT, OP_MULTIPLY,
                              OP_DIVIDE, OP_COMPARE)

N = 100000
OPERATIONS = [("Сложение", OP_ADD), ("Вычитание", OP_SUBTRACT),
              ("Умножение", OP_MULTIPLY), ("Деление", OP_DIVIDE),
              ("Сравнение", OP_COMPARE)]
DATA = [("малые числа 1/2 и 1/3", (1, 2, 1, 3)),
        ("большие числа", (123456789, 987654321, 192837465, 918273645))]

for name, library in (("Вариант 1", StaticLibrary()),
                      ("Вариант 2", DynamicLibrary())):
    print(name)
    for data_name, args in DATA:
        for op_name, op in OPERATIONS:
            library.calculate(*args, op)  # прогрев
            start = time.perf_counter()
            for _ in range(N):
                library.calculate(*args, op)
            total = time.perf_counter() - start
            print(f"  {data_name:22} {op_name:10} {total / N * 1e6:7.2f} мкс")