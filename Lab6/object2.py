import random
import tkinter as tk

import link


class Object2:
    def __init__(self, root):
        self.root = root
        self.root.title("Object2")
        self.root.geometry("440x360+620+120")
        self.matrix = []

        self.info = tk.Label(self.root, text="Очікування даних від Lab6", anchor=tk.W)
        self.info.pack(fill=tk.X, padx=8, pady=(8, 4))
        self.text = tk.Text(self.root, font=("Consolas", 12), wrap=tk.NONE, state=tk.DISABLED)
        self.text.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        self.server = link.MessageServer(self.root, link.OBJECT2, self.on_message)

    def on_message(self, message):
        command = message.get("command")
        if command == "ping":
            return "ok"
        if command == "generate":
            self.place(message["geometry"])
            self.generate(message["n"], message["min"], message["max"])
            self.show(message["min"], message["max"])
            self.copy_to_clipboard()
            return "ok"
        if command == "exit":
            self.root.after(100, self.root.destroy)
            return "ok"
        return "unknown"

    def place(self, geometry):
        self.root.geometry(geometry)
        self.root.deiconify()
        self.root.lift()

    def generate(self, n, low, high):
        self.matrix = [[random.randint(low, high) for _ in range(n)] for _ in range(n)]

    def matrix_text(self):
        width = max(len(str(value)) for row in self.matrix for value in row)
        lines = []
        for row in self.matrix:
            lines.append(" ".join(str(value).rjust(width) for value in row))
        return "\n".join(lines)

    def show(self, low, high):
        n = len(self.matrix)
        self.info.config(text=f"Матриця {n}x{n}, значення від {low} до {high}")
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", self.matrix_text())
        self.text.config(state=tk.DISABLED)

    def copy_to_clipboard(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.matrix_text())
        self.root.update()


def main():
    root = tk.Tk()
    try:
        Object2(root)
    except OSError:
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
