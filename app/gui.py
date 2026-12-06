"""Графическое окно для работы с рациональными числами."""
import tkinter as tk
from tkinter import messagebox

from rational_wrapper import (StaticLibrary, DynamicLibrary, RationalError,
                              OP_ADD, OP_SUBTRACT, OP_MULTIPLY, OP_DIVIDE,
                              OP_COMPARE)

OPERATIONS = [("Сложение", OP_ADD, "+"), ("Вычитание", OP_SUBTRACT, "−"),
              ("Умножение", OP_MULTIPLY, "×"), ("Деление", OP_DIVIDE, "÷"),
              ("Сравнение", OP_COMPARE, "?")]
LIMIT = 2 ** 63

BG = "#eef1f6"
CARD = "#ffffff"
ACCENT = "#2f6fed"
ACCENT_DARK = "#1f56c4"
TEXT = "#1f2937"
MUTED = "#6b7280"
OK = "#15803d"
ERROR = "#b91c1c"
FONT = "Segoe UI"


class FractionInput(tk.Frame):
    """Дробь в виде столбика: числитель, черта, знаменатель."""

    def __init__(self, master):
        super().__init__(master, bg=CARD)
        self.numerator = self._entry()
        self.numerator.pack()
        tk.Frame(self, bg=TEXT, height=2).pack(fill="x", pady=6)
        self.denominator = self._entry()
        self.denominator.pack()

    def _entry(self):
        return tk.Entry(self, width=10, justify="center", font=(FONT, 18),
                        relief="flat", bg="#f8fafc", fg=TEXT,
                        insertbackground=TEXT, highlightthickness=1,
                        highlightbackground="#cbd5e1", highlightcolor=ACCENT)

    def get(self):
        return self.numerator.get().strip(), self.denominator.get().strip()

    def clear(self):
        self.numerator.delete(0, "end")
        self.denominator.delete(0, "end")


class CalculatorApp(tk.Tk):
    def __init__(self, backends):
        """backends – список пар (название способа, объект библиотеки)."""
        super().__init__()
        self.backends = backends
        self.title("Рациональные числа")
        self.configure(bg=BG)
        self.resizable(False, False)

        card = tk.Frame(self, bg=CARD, padx=30, pady=24)
        card.pack(padx=24, pady=24)

        tk.Label(card, text="Калькулятор обыкновенных дробей", bg=CARD, fg=TEXT,
                 font=(FONT, 17, "bold")).pack(anchor="w")
        tk.Label(card, text="Введите числитель и знаменатель каждой дроби",
                 bg=CARD, fg=MUTED, font=(FONT, 10)).pack(anchor="w", pady=(2, 14))

        mode = tk.Frame(card, bg=CARD)
        mode.pack(anchor="w", pady=(0, 16))
        tk.Label(mode, text="Способ хранения дробей", bg=CARD, fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w")
        self.variant = tk.IntVar(value=0)
        for index, (title, _) in enumerate(backends):
            tk.Radiobutton(mode, text=title, variable=self.variant, value=index,
                           bg=CARD, fg=TEXT, activebackground=CARD,
                           font=(FONT, 11), cursor="hand2").pack(anchor="w")

        fractions = tk.Frame(card, bg=CARD)
        fractions.pack(pady=(0, 18))
        self.first = FractionInput(fractions)
        self.first.grid(row=0, column=0)
        self.symbol = tk.Label(fractions, text=OPERATIONS[0][2], bg=CARD,
                               fg=ACCENT, font=(FONT, 28, "bold"), width=3)
        self.symbol.grid(row=0, column=1)
        self.second = FractionInput(fractions)
        self.second.grid(row=0, column=2)

        buttons = tk.Frame(card, bg=CARD)
        buttons.pack(pady=(0, 18))
        self.operation_buttons = []
        for index, (name, _, _) in enumerate(OPERATIONS):
            button = tk.Button(buttons, text=name, font=(FONT, 10), relief="flat",
                               bd=0, padx=12, pady=7, cursor="hand2",
                               command=lambda i=index: self.select(i))
            button.grid(row=0, column=index, padx=3)
            self.operation_buttons.append(button)
        self.select(0)

        actions = tk.Frame(card, bg=CARD)
        actions.pack(pady=(0, 18))
        calc = tk.Button(actions, text="Вычислить", command=self.calculate,
                         bg=ACCENT, fg="white", activebackground=ACCENT_DARK,
                         activeforeground="white", font=(FONT, 12, "bold"),
                         relief="flat", bd=0, padx=26, pady=9, cursor="hand2")
        calc.grid(row=0, column=0, padx=6)
        calc.bind("<Enter>", lambda _e: calc.config(bg=ACCENT_DARK))
        calc.bind("<Leave>", lambda _e: calc.config(bg=ACCENT))
        tk.Button(actions, text="Очистить", command=self.clear, bg="#e5e7eb",
                  fg=TEXT, activebackground="#d1d5db", font=(FONT, 12),
                  relief="flat", bd=0, padx=20, pady=9, cursor="hand2").grid(
            row=0, column=1, padx=6)

        result_card = tk.Frame(card, bg="#f8fafc", padx=16, pady=12,
                               highlightthickness=1, highlightbackground="#e2e8f0")
        result_card.pack(fill="x")
        tk.Label(result_card, text="Результат", bg="#f8fafc", fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w")
        self.result = tk.Label(result_card, text="—", bg="#f8fafc", fg=TEXT,
                               font=(FONT, 18, "bold"), wraplength=420,
                               justify="left")
        self.result.pack(anchor="w", pady=(4, 0))
        self.method = tk.Label(result_card, text="", bg="#f8fafc", fg=MUTED,
                               font=(FONT, 10), wraplength=420, justify="left")
        self.method.pack(anchor="w", pady=(6, 0))

        self.bind("<Return>", lambda _e: self.calculate())
        self.first.numerator.focus_set()

    def select(self, index):
        self.current = index
        for i, button in enumerate(self.operation_buttons):
            if i == index:
                button.config(bg=ACCENT, fg="white", activebackground=ACCENT,
                              activeforeground="white")
            else:
                button.config(bg="#e5e7eb", fg=TEXT, activebackground="#d1d5db",
                              activeforeground=TEXT)
        self.symbol.config(text=OPERATIONS[index][2])

    def show(self, text, ok, method=""):
        self.result.config(text=text, fg=OK if ok else ERROR)
        self.method.config(text=method)

    def clear(self):
        self.first.clear()
        self.second.clear()
        self.result.config(text="—", fg=TEXT)
        self.method.config(text="")
        self.first.numerator.focus_set()

    def calculate(self):
        try:
            values = [int(text) for text in self.first.get() + self.second.get()]
        except ValueError:
            self.show("Ошибка: нужно ввести целые числа", False)
            return
        if any(not -LIMIT <= v < LIMIT for v in values):
            self.show("Ошибка: число не помещается в long long", False)
            return

        title, backend = self.backends[self.variant.get()]
        method = "Способ: " + title
        operation = OPERATIONS[self.current][1]
        try:
            text = backend.calculate(*values, operation)
        except RationalError as error:
            self.show(f"Ошибка: {error}", False, method)
            return
        self.show(text, True, method)


if __name__ == "__main__":
    try:
        app = CalculatorApp([
            ("Вариант 1 – без динамической памяти", StaticLibrary()),
            ("Вариант 2 – с динамической памятью", DynamicLibrary()),
        ])
    except FileNotFoundError as error:
        messagebox.showerror("Ошибка", str(error))
    else:
        app.mainloop()