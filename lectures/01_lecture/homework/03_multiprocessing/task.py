
# ═══════════════════════════════════════════════════════════
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ — не меняйте их
# ═══════════════════════════════════════════════════════════

def is_prime(n: int) -> bool:

    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def heavy_compute(x: int) -> int:

    total = 0
    for n in range(2, x + 1):
        if is_prime(n):
            total += n
    return total

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 3.1 — Пул процессов
# ═══════════════════════════════════════════════════════════


def compute_sequential(numbers: list[int]) -> list[int]:
    result = []
    for num in numbers:
        result.append(heavy_compute(num))
    return result


def compute_parallel_pool(numbers: list[int], processes: int = 4) -> list[int]:
    from multiprocessing import Pool

    with Pool(processes=processes) as pool:
        res = pool.map(heavy_compute, numbers)
    return res

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 3.2 — ThreadPool vs Pool (сравнение)
# ═══════════════════════════════════════════════════════════


def compute_with_threads(numbers: list[int], workers: int = 4) -> list[int]:
    from concurrent import futures

    with futures.ThreadPoolExecutor(max_workers=workers) as executor:
        res = list(executor.map(heavy_compute, numbers))
    return res
