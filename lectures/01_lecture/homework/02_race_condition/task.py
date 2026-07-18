from threading import Lock
import time
import threading


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 2.1 — Имитация гонки
# ═══════════════════════════════════════════════════════════


def increment_with_race(counter: list[int], times: int) -> None:
    for _ in range(times):
        current = counter[0]
        time.sleep(0.00001)
        counter[0] = current + 1


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 2.2 — Исправление через Lock
# ═══════════════════════════════════════════════════════════


def increment_safe(counter: list[int], times: int, lock: threading.Lock) -> None:

    for _ in range(times):
        time.sleep(0.000001)
        with lock:
            current = counter[0]
            counter[0] = current + 1

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 2.3 — Банковский счёт (повышенная сложность)
# ═══════════════════════════════════════════════════════════


class InsufficientFundsError(Exception):
    pass


class BankAccount:

    def __init__(self, initial_balance: float = 0.0) -> None:
        self.balance = initial_balance
        self.lock = Lock()

    def deposit(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("negative amount")

        with self.lock:
            self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("negative amount")
        with self.lock:
            if self.balance >= amount:
                self.balance -= amount
            else:
                raise InsufficientFundsError("insufficient funds")

    def get_balance(self) -> float:
        with self.lock:
            return self.balance
