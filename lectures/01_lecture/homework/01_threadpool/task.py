from typing import Callable
from concurrent import futures
from threading import Lock

# ═══════════════════════════════════════════════════════════
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ═══════════════════════════════════════════════════════════


def fetch_one(url: str) -> str:

    import time

    time.sleep(0.05)
    return f"data:{url}"


def fetch_one_with_delay(url_delay: tuple[str, float]) -> str:

    url, delay = url_delay
    import time

    time.sleep(delay)
    return f"data:{url}"


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 1.1 — Базовый пул потоков
# ═══════════════════════════════════════════════════════════
def download(url: str) -> str:
    return f"data:{url}"


def fetch_all(urls: list[str], max_workers: int = 4) -> list[str]:
    executor = futures.ThreadPoolExecutor(max_workers)
    res = list(executor.map(fetch_one, urls))
    return res

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 1.2 — Обработка ошибок
# ═══════════════════════════════════════════════════════════


def check(url: str) -> str | None:
    if "bad" in url:
        return None
    try:
        link = fetch_one(url)
        return link
    except:
        return None


def fetch_all_with_errors(urls: list[str], max_workers: int = 4) -> list[str | None]:
    executor = futures.ThreadPoolExecutor(max_workers=max_workers)
    res = list(executor.map(check, urls))
    return res

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 1.3 — Прогресс-бар (повышенная сложность)
# ═══════════════════════════════════════════════════════════


def counts(completed: int, total: int) -> None:
    print(F"{completed}/{total}")


def fetch_all_with_progress(
    urls: list[str],
    max_workers: int = 4,
    progress_callback: Callable[[int, int], None] | None = None,
) -> list[str]:

    total = len(urls)
    count = 0
    lock = Lock()

    def process(url: str) -> int:
        nonlocal count
        link = fetch_one(url)
        with lock:
            count += 1
            if progress_callback:
                progress_callback(count, total)
        return link

    executor = futures.ThreadPoolExecutor(max_workers=max_workers)
    res = list(executor.map(process, urls))
    return res
