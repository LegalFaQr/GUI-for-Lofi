import tkinter as tk
from tkinter import messagebox

try:
    # Reuse the existing safe evaluator
    from caclulator import Calculator  # note: filename is intentionally spelled this way
except Exception:  # fallback if import fails
    Calculator = None


class TkCalculator(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Calculator")
        self.resizable(False, False)

        self.calculator = Calculator() if Calculator is not None else None

        self.expression_var = tk.StringVar()

        self._build_ui()
        self._bind_keys()

    def _build_ui(self) -> None:
        container = tk.Frame(self, padx=8, pady=8)
        container.grid(row=0, column=0, sticky="nsew")

        entry = tk.Entry(
            container,
            textvariable=self.expression_var,
            font=("Segoe UI", 18),
            justify="right",
            bd=8,
            relief="sunken"
        )
        entry.grid(row=0, column=0, columnspan=4, sticky="nsew", pady=(0, 8))
        entry.focus_set()

        # Button layout
        # Each tuple: (text, row, col, colspan)
        buttons = [
            ("C", 1, 0, 1), ("DEL", 1, 1, 1), ("%", 1, 2, 1), ("/", 1, 3, 1),
            ("7", 2, 0, 1), ("8", 2, 1, 1), ("9", 2, 2, 1), ("*", 2, 3, 1),
            ("4", 3, 0, 1), ("5", 3, 1, 1), ("6", 3, 2, 1), ("-", 3, 3, 1),
            ("1", 4, 0, 1), ("2", 4, 1, 1), ("3", 4, 2, 1), ("+", 4, 3, 1),
            ("0", 5, 0, 2), (".", 5, 2, 1), ("=", 5, 3, 1),
        ]

        for text, r, c, span in buttons:
            btn = tk.Button(
                container,
                text=text,
                font=("Segoe UI", 14),
                width=5,
                command=lambda t=text: self._on_button(t)
            )
            btn.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=2, pady=2)

        # Grid weight for responsiveness
        for i in range(6):
            container.rowconfigure(i, weight=1)
        for j in range(4):
            container.columnconfigure(j, weight=1)

    def _bind_keys(self) -> None:
        self.bind("<Return>", lambda _e: self._evaluate())
        self.bind("=", lambda _e: self._evaluate())
        self.bind("<Escape>", lambda _e: self._clear())
        self.bind("<BackSpace>", lambda _e: self._delete())

        for key in "0123456789.+-*/%()":
            self.bind(key, self._insert_key)

    def _insert_key(self, event: tk.Event) -> None:  # type: ignore[name-defined]
        self.expression_var.set(self.expression_var.get() + event.char)

    def _on_button(self, label: str) -> None:
        if label == "C":
            self._clear()
        elif label == "DEL":
            self._delete()
        elif label == "=":
            self._evaluate()
        else:
            self.expression_var.set(self.expression_var.get() + label)

    def _clear(self) -> None:
        self.expression_var.set("")

    def _delete(self) -> None:
        current = self.expression_var.get()
        if current:
            self.expression_var.set(current[:-1])

    def _evaluate(self) -> None:
        expr = self.expression_var.get().strip()
        if not expr:
            return
        try:
            if self.calculator is not None:
                result = self.calculator.evaluate(expr)
            else:
                # Simple, very restricted fallback using Python eval safeguards disabled.
                # This should rarely execute; prefer the Calculator for safety.
                result = eval(expr, {"__builtins__": {}}, {})  # noqa: S307
            # Normalize integer-looking floats
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.expression_var.set(str(result))
        except ZeroDivisionError:
            messagebox.showerror("Error", "Division by zero")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid expression: {e}")


def main() -> None:
    app = TkCalculator()
    app.mainloop()


if __name__ == "__main__":
    main()


