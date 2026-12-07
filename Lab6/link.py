import queue
import threading
from multiprocessing import AuthenticationError
from multiprocessing.connection import Client, Listener

AUTHKEY = b"oop-lab6"
OBJECT2 = r"\\.\pipe\oop_lab6_object2"
OBJECT3 = r"\\.\pipe\oop_lab6_object3"
POLL_DELAY = 30


def send(address, message):
    with Client(address, authkey=AUTHKEY) as connection:
        connection.send(message)
        return connection.recv()


def is_running(address):
    try:
        return send(address, {"command": "ping"}) == "ok"
    except (OSError, EOFError):
        return False


class MessageServer:
    def __init__(self, root, address, handler):
        self.root = root
        self.handler = handler
        self.inbox = queue.Queue()
        self.listener = Listener(address, authkey=AUTHKEY)
        threading.Thread(target=self._serve, daemon=True).start()
        self.root.after(POLL_DELAY, self._dispatch)

    def _serve(self):
        while True:
            try:
                connection = self.listener.accept()
            except AuthenticationError:
                continue
            except OSError:
                return
            with connection:
                try:
                    message = connection.recv()
                except EOFError:
                    continue
                answer = queue.Queue(maxsize=1)
                self.inbox.put((message, answer))
                connection.send(answer.get())

    def _dispatch(self):
        while not self.inbox.empty():
            message, answer = self.inbox.get()
            answer.put(self.handler(message))
        self.root.after(POLL_DELAY, self._dispatch)
