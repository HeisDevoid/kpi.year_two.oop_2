import subprocess
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import link

BASE_DIR = Path(__file__).resolve().parent
START_TIMEOUT = 5.0
MAX_N = 10
GAP = 20
OBJECT2_SIZE = (440, 360)
OBJECT3_SIZE = (360, 200)


class ParamsDialog:
    def __init__(self, parent, n, low, high):
        self.result = None
        self.window = tk.Toplevel(parent)
        self.window.title("Параметри")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.bind("<Return>", lambda event: self.on_ok())
        self.window.bind("<Escape>", lambda event: self.window.destroy())

        self.fields = {}
        for row, (key, label, value) in enumerate((
            ("n", "Розмір матриці n:", n),
            ("min", "Min:", low),
            ("max", "Max:", high),
        )):
            tk.Label(self.window, text=label).grid(row=row, column=0, sticky=tk.W, padx=12, pady=4)
            entry = tk.Entry(self.window, width=12)
            entry.insert(0, str(value))
            entry.grid(row=row, column=1, padx=12, pady=4)
            self.fields[key] = entry

        buttons = tk.Frame(self.window)
        buttons.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(buttons, text="Виконати", width=10, command=self.on_ok).pack(side=tk.LEFT, padx=5)
        tk.Button(buttons, text="Відміна", width=10, command=self.window.destroy).pack(side=tk.LEFT, padx=5)

        x = parent.winfo_rootx() + 40
        y = parent.winfo_rooty() + 20
        self.window.geometry(f"+{x}+{y}")
        self.window.grab_set()
        self.fields["n"].focus_set()

    def on_ok(self):
        try:
            n = int(self.fields["n"].get())
            low = int(self.fields["min"].get())
            high = int(self.fields["max"].get())
        except ValueError:
            messagebox.showerror("Помилка", "Потрібно ввести цілі числа", parent=self.window)
            return
        if not 1 <= n <= MAX_N:
            messagebox.showerror("Помилка", f"n має бути від 1 до {MAX_N}", parent=self.window)
            return
        if low > high:
            messagebox.showerror("Помилка", "Min не може бути більшим за Max", parent=self.window)
            return
        self.result = (n, low, high)
        self.window.destroy()

    def run(self):
        self.window.wait_window()
        return self.result


class Manager:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab6")
        self.root.geometry("380x220+60+120")
        self.params = (5, -10, 10)
        self.status = tk.StringVar(value="Оберіть \"Робота > Виконати...\"")
        tk.Label(self.root, textvariable=self.status, wraplength=340, justify=tk.LEFT).pack(expand=True, padx=12)
        self._create_menu()
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

    def _create_menu(self):
        menu = tk.Menu(self.root)

        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Вихід", command=self.on_exit)
        menu.add_cascade(label="Файл", menu=file_menu)

        work_menu = tk.Menu(menu, tearoff=0)
        work_menu.add_command(label="Виконати...", command=self.on_run)
        menu.add_cascade(label="Робота", menu=work_menu)

        self.root.config(menu=menu)

    def on_run(self):
        params = ParamsDialog(self.root, *self.params).run()
        if params is None:
            return
        self.params = params
        n, low, high = params
        geometry2, geometry3 = self.layout()

        self.set_status("Пошук Object2...")
        if not self.ensure_running(link.OBJECT2, "object2.py"):
            self.fail("Не вдалося запустити Object2")
            return
        message = {"command": "generate", "n": n, "min": low, "max": high, "geometry": geometry2}
        if self.request(link.OBJECT2, message) != "ok":
            self.fail("Object2 не виконав команду")
            return

        self.set_status("Пошук Object3...")
        if not self.ensure_running(link.OBJECT3, "object3.py"):
            self.fail("Не вдалося запустити Object3")
            return
        if self.request(link.OBJECT3, {"command": "calculate", "geometry": geometry3}) != "ok":
            self.fail("Object3 не зміг обробити дані з буфера обміну")
            return

        self.set_status(f"Готово: матриця {n}x{n}, значення від {low} до {high}")
        self.root.focus_force()

    def layout(self):
        self.root.update_idletasks()
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        x2 = x + self.root.winfo_width() + GAP
        x3 = x2 + OBJECT2_SIZE[0] + GAP
        y3 = y
        if x3 + OBJECT3_SIZE[0] > self.root.winfo_screenwidth():
            x3 = x
            y3 = y + self.root.winfo_height() + 3 * GAP
        geometry2 = f"{OBJECT2_SIZE[0]}x{OBJECT2_SIZE[1]}+{x2}+{y}"
        geometry3 = f"{OBJECT3_SIZE[0]}x{OBJECT3_SIZE[1]}+{x3}+{y3}"
        return geometry2, geometry3

    def ensure_running(self, address, script):
        if link.is_running(address):
            return True
        subprocess.Popen([self.interpreter(), str(BASE_DIR / script)], cwd=BASE_DIR)
        deadline = time.monotonic() + START_TIMEOUT
        while time.monotonic() < deadline:
            time.sleep(0.1)
            if link.is_running(address):
                return True
        return False

    @staticmethod
    def request(address, message):
        try:
            return link.send(address, message)
        except (OSError, EOFError):
            return None

    @staticmethod
    def interpreter():
        windowed = Path(sys.executable).with_name("pythonw.exe")
        if windowed.exists():
            return str(windowed)
        return sys.executable

    def set_status(self, text):
        self.status.set(text)
        self.root.update_idletasks()

    def fail(self, text):
        self.set_status(text)
        messagebox.showerror("Lab6", text, parent=self.root)

    def on_exit(self):
        for address in (link.OBJECT2, link.OBJECT3):
            self.request(address, {"command": "exit"})
        self.root.destroy()


def main():
    root = tk.Tk()
    Manager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
