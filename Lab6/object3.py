import tkinter as tk

import link


def parse_matrix(text):
    rows = []
    for line in text.strip().splitlines():
        if line.strip():
            rows.append([int(value) for value in line.split()])
    if not rows or any(len(row) != len(rows) for row in rows):
        raise ValueError("у буфері обміну немає квадратної матриці")
    return rows


def determinant(matrix):
    a = [row[:] for row in matrix]
    n = len(a)
    sign = 1
    previous = 1
    for k in range(n - 1):
        if a[k][k] == 0:
            for i in range(k + 1, n):
                if a[i][k] != 0:
                    a[k], a[i] = a[i], a[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) // previous
        previous = a[k][k]
    return sign * a[n - 1][n - 1]


class Object3:
    def __init__(self, root):
        self.root = root
        self.root.title("Object3")
        self.root.geometry("360x200+1080+120")

        self.info = tk.Label(self.root, text="Очікування даних від Lab6", wraplength=330, justify=tk.LEFT)
        self.info.pack(fill=tk.X, padx=10, pady=(14, 6))
        self.result = tk.Label(self.root, font=("Segoe UI", 18, "bold"), wraplength=330)
        self.result.pack(expand=True, padx=10)

        self.server = link.MessageServer(self.root, link.OBJECT3, self.on_message)

    def on_message(self, message):
        command = message.get("command")
        if command == "ping":
            return "ok"
        if command == "calculate":
            self.place(message["geometry"])
            return self.calculate()
        if command == "exit":
            self.root.after(100, self.root.destroy)
            return "ok"
        return "unknown"

    def place(self, geometry):
        self.root.geometry(geometry)
        self.root.deiconify()
        self.root.lift()

    def calculate(self):
        try:
            matrix = parse_matrix(self.root.clipboard_get())
        except (tk.TclError, ValueError) as error:
            self.info.config(text=f"Помилка: {error}")
            self.result.config(text="")
            return "error"
        n = len(matrix)
        self.info.config(text=f"З буфера обміну зчитано матрицю {n}x{n}")
        self.result.config(text=f"det = {determinant(matrix)}")
        return "ok"


def main():
    root = tk.Tk()
    try:
        Object3(root)
    except OSError:
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
