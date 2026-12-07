import tkinter as tk

import module1
import module2
import module3
import utils


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab1")
        self.root.geometry("560x340")
        self.message = tk.StringVar(value="Оберіть пункт меню \"Роботи\"")
        tk.Label(self.root, textvariable=self.message, font=("Segoe UI", 16)).pack(expand=True)
        self._create_menu()

    def _create_menu(self):
        menu = tk.Menu(self.root)

        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        menu.add_cascade(label="Файл", menu=file_menu)

        work_menu = tk.Menu(menu, tearoff=0)
        work_menu.add_command(label="Робота1", command=self.on_work1)
        work_menu.add_command(label="Робота2", command=self.on_work2)
        menu.add_cascade(label="Роботи", menu=work_menu)

        self.root.config(menu=menu)

    def on_work1(self):
        value = module1.run(self.root)
        if value is None:
            self.message.set("Робота1: скасовано")
        else:
            self.message.set(f"Вибране число: {value}")

    def on_work2(self):
        while True:
            if module2.run(self.root) != utils.NEXT:
                self.message.set("Робота2: скасовано")
                return
            result = module3.run(self.root)
            if result == utils.OK:
                self.message.set("Робота2: виконано")
                return
            if result != utils.BACK:
                self.message.set("Робота2: скасовано")
                return


def main():
    root = tk.Tk()
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
