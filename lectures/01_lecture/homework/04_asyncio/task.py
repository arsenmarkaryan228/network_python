import asyncio

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.1 — Первая корутина
# ═══════════════════════════════════════════════════════════


async def fetch_one_async(url: str) -> str:
    await asyncio.sleep(0.05)
    return f"data:{url}"

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.2 — Параллельный запуск
# ═══════════════════════════════════════════════════════════


async def fetch_all_async(urls: list[str]) -> list[str]:
    tasks = [fetch_one_async(url) for url in urls]
    res = await asyncio.gather(*tasks)
    return res

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.3 — Групповой запуск (TaskGroup)
# ═══════════════════════════════════════════════════════════

# Вспомогательная функция — не менять


async def fetch_with_delay(name: str, delay: float, fail: bool = False) -> str:
    await asyncio.sleep(delay)
    if fail:
        raise ValueError(f"Ошибка загрузки {name}")
    return f"data:{name}"


async def run_task_group(names: list[str]) -> dict[str, str | None]:
    ans = {}
    tasks = {}

    try:
        async with asyncio.TaskGroup() as tg:
            for name in names:
                task = tg.create_task(
                    fetch_with_delay(name, delay=0.1, fail=("bad" in name))
                )
                tasks[name] = task
    except* (Exception):
        pass

    for name, task in tasks.items():
        try:
            ans[name] = task.result()
        except Exception:
            ans[name] = None

    if all(v is None for v in ans.values()):
        return {}
    return ans

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.4 — Таймауты
# ═══════════════════════════════════════════════════════════


async def fetch_with_timeout(url: str, delay: float, timeout: float) -> str:
    try:
        async def fetch_with_delay():
            await asyncio.sleep(delay)
            return f"data:{url}"

        res = await asyncio.wait_for(
            fetch_with_delay(),
            timeout
        )
    except asyncio.TimeoutError:
        raise TimeoutError

    return res

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.5 — Отмена задач
# ═══════════════════════════════════════════════════════════


async def cancellable_worker(name: str, steps: int) -> str:
    try:
        for step in range(1, steps + 1):
            await asyncio.sleep(0.1)
            print(f"{name}: шаг {step}")
        return (f"{name}: готов после {steps} шагов")
    except asyncio.CancelledError:
        print(f"  {name}: очищаю ресурсы...")
        raise


async def run_with_cancel(name: str, steps: int, cancel_after: float) -> str | None:
    task = asyncio.create_task(
        cancellable_worker(name, steps)
    )
    await asyncio.sleep(cancel_after)
    task.cancel()

    try:
        res = await task
        return res
    except asyncio.CancelledError:
        return None


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.6 — Асинхронный as_completed
# ═══════════════════════════════════════════════════════════


async def fast_or_slow(name: str, delay: float) -> str:
    """Имитация быстрой или медленной загрузки.

    НЕ МЕНЯТЬ.
    """
    await asyncio.sleep(delay)
    return f"{name}: готов за {delay}с"


async def fetch_as_completed(tasks: list[tuple[str, float]]) -> list[str]:
    lis = []
    for name, delay in tasks:
        lis.append(
            fast_or_slow(name=name, delay=delay)
        )

    res = []
    for i in asyncio.as_completed(fs=lis):
        result = await i
        res.append(result)

    return res

# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.7 — Смешивание sync и async (повышенная сложность)
# ═══════════════════════════════════════════════════════════


def blocking_compute(x: int) -> int:
    """CPU-bound функция: проверка на простоту.

    НЕ МЕНЯТЬ. Это синхронная блокирующая функция.
    """
    import math
    import time

    time.sleep(0.01)  # имитация тяжёлого вычисления
    for i in range(2, int(math.sqrt(x)) + 1):
        if x % i == 0:
            return 0
    return x  # простое число


async def async_process_numbers(numbers: list[int], max_workers: int = 4) -> list[int]:
    from concurrent import futures

    with futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        loop = asyncio.get_running_loop()
        tasks = []
        for num in numbers:
            tasks.append(
                loop.run_in_executor(executor, blocking_compute, num)
            )

        res = await asyncio.gather(*tasks)
    return res
