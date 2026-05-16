#!/usr/bin/env python3
"""
Порівняння алгоритмів сортування: злиттям, вставками та Timsort.

Емпіричний аналіз за допомогою timeit на різних наборах даних
(випадкові, майже відсортовані, зворотні, мало унікальних значень).

Використання:
    python3 task3.py
    python3 task3.py --quick
    python3 task3.py -h
"""

from __future__ import annotations

import argparse
import random
import sys
import timeit
from typing import Callable

REPEAT = 5
NUMBER = 3

SIZES_FULL = (500, 2_000, 10_000, 50_000)
SIZES_INSERTION = (500, 2_000, 10_000)
SIZES_QUICK = (200, 1_000, 5_000)


def merge_sort(arr: list) -> list:
    """Сортування злиттям. Складність: O(n log n) у середньому та гіршому випадку."""
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left: list, right: list) -> list:
    result: list = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def insertion_sort(arr: list) -> list:
    """Сортування вставками. Складність: O(n²) у середньому та гіршому випадку."""
    a = arr[:]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def timsort_sort(arr: list) -> list:
    """Вбудований Timsort Python (sorted). Складність: O(n log n); на частково відсортованих — ближче до O(n)."""
    return sorted(arr)


def random_data(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    return [rng.randint(0, n * 10) for _ in range(n)]


def nearly_sorted_data(n: int, seed: int) -> list[int]:
    data = list(range(n))
    rng = random.Random(seed)
    swaps = max(1, n // 20)
    for _ in range(swaps):
        i, j = rng.randrange(n), rng.randrange(n)
        data[i], data[j] = data[j], data[i]
    return data


def reversed_data(n: int) -> list[int]:
    return list(range(n, 0, -1))


def few_unique_data(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    pool = [1, 2, 3, 4, 5, 10, 20, 50]
    return [rng.choice(pool) for _ in range(n)]


def sorted_data(n: int) -> list[int]:
    return list(range(n))


DATASETS: dict[str, Callable[[int, int], list[int]]] = {
    "випадкові": random_data,
    "майже відсортовані": nearly_sorted_data,
    "зворотний порядок": lambda n, seed: reversed_data(n),
    "мало унікальних": few_unique_data,
    "відсортовані": lambda n, seed: sorted_data(n),
}

ALGORITHMS: dict[str, Callable[[list], list]] = {
    "злиттям": merge_sort,
    "вставками": insertion_sort,
    "Timsort (sorted)": timsort_sort,
}


def measure(
    sort_fn: Callable[[list], list],
    data: list[int],
    repeat: int = REPEAT,
    number: int = NUMBER,
) -> float:
    """Повертає найкращий (мінімальний) час у секундах на один прогін."""
    snapshot = data[:]

    def run() -> None:
        sort_fn(snapshot[:])

    times = timeit.repeat(run, repeat=repeat, number=number)
    return min(times) / number


def format_time(seconds: float) -> str:
    if seconds < 1e-6:
        return f"{seconds * 1e9:.2f} нс"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.2f} мкс"
    if seconds < 1:
        return f"{seconds * 1e3:.2f} мс"
    return f"{seconds:.3f} с"


def print_theory() -> None:
    print("=" * 72)
    print("Теоретична складність")
    print("=" * 72)
    rows = [
        ("Алгоритм", "Середній", "Гірший", "Найкращий", "Пам'ять"),
        ("Злиттям", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)"),
        ("Вставками", "O(n²)", "O(n²)", "O(n)", "O(1)"),
        ("Timsort", "O(n log n)", "O(n log n)", "O(n)*", "O(n)"),
    ]
    for row in rows:
        print(f"  {row[0]:<14} {row[1]:<14} {row[2]:<14} {row[3]:<14} {row[4]}")
    print("  * Timsort на майже відсортованих даних працює за ~O(n).\n")


def run_benchmarks(sizes: tuple[int, ...], insertion_sizes: tuple[int, ...]) -> dict:
    results: dict = {}
    for ds_name, ds_fn in DATASETS.items():
        results[ds_name] = {}
        for size in sizes:
            data = ds_fn(size, 42)
            results[ds_name][size] = {}
            for alg_name, sort_fn in ALGORITHMS.items():
                if alg_name == "вставками" and size not in insertion_sizes:
                    results[ds_name][size][alg_name] = None
                    continue
                t = measure(sort_fn, data)
                results[ds_name][size][alg_name] = t
    return results


def print_results(results: dict, sizes: tuple[int, ...]) -> None:
    col_w = 16
    for ds_name, by_size in results.items():
        print("=" * 72)
        print(f"Набір даних: {ds_name}")
        print("=" * 72)
        header = f"{'n':>8}" + "".join(f"{a:>{col_w}}" for a in ALGORITHMS)
        print(header)
        print("-" * len(header))
        for size in sizes:
            row = f"{size:>8}"
            for alg_name in ALGORITHMS:
                t = by_size[size][alg_name]
                if t is None:
                    row += f"{'—':>{col_w}}"
                else:
                    row += f"{format_time(t):>{col_w}}"
            print(row)
        print()

    print("=" * 72)
    print("Timsort vs інші (кратність швидше на випадкових даних)")
    print("=" * 72)
    target_size = max(sizes)
    if target_size in results.get("випадкові", {}):
        rnd = results["випадкові"][target_size]
        t_ts = rnd.get("Timsort (sorted)")
        if t_ts and t_ts > 0:
            for alg_name, t in rnd.items():
                if t is None or alg_name == "Timsort (sorted)":
                    continue
                ratio = t / t_ts
                print(f"  {alg_name:20} у {ratio:.1f} разів повільніше за Timsort")
    print()


def print_scaling(results: dict) -> None:
    """Перевірка зростання часу при збільшенні n (випадкові дані)."""
    print("=" * 72)
    print("Масштабування на випадкових даних (відношення часу при збільшенні n)")
    print("=" * 72)
    by_size = results.get("випадкові", {})
    sizes = sorted(by_size.keys())
    if len(sizes) < 2:
        return
    for alg_name in ALGORITHMS:
        times = []
        valid_sizes = []
        for n in sizes:
            t = by_size[n].get(alg_name)
            if t is not None:
                valid_sizes.append(n)
                times.append(t)
        if len(times) < 2:
            continue
        n1, n2 = valid_sizes[0], valid_sizes[-1]
        t1, t2 = times[0], times[-1]
        if t1 > 0:
            growth = t2 / t1
            size_ratio = n2 / n1
            print(
                f"  {alg_name:20} n {n1}→{n2} (×{size_ratio:.0f}): "
                f"час ×{growth:.1f}  (теор. ~×{size_ratio:.0f} для n log n, "
                f"~×{size_ratio**2:.0f} для n²)"
            )
    print()


def print_conclusions() -> None:
    print("=" * 72)
    print("ВИСНОВКИ")
    print("=" * 72)
    print(
        """
1. Сортування вставками має квадратичну складність O(n²). На великих
   масивах (десятки тисяч елементів) воно стає непрактичним: час зростає
   приблизно пропорційно n², що підтверджує емпіричні заміри.

2. Сортування злиттям стабільно демонструє поведінку O(n log n) на всіх
   типах наборів, але реалізація на чистому Python повільніша за вбудований
   Timsort через інтерпретатор і відсутність низькорівневих оптимізацій.

3. Timsort (sorted / list.sort) — гібрид злиття та вставок: на малих
   підмасивах (~64 елементи) використовує вставки, на великих — злиття;
   виявляє вже відсортовані ділянки (runs). Тому на майже відсортованих
   і повністю відсортованих даних він значно швидший за злиття на Python
   і на порядки швидший за вставки на великих n.

4. Поєднання переваг обох підходів + оптимізації в C у реалізації CPython
   пояснюють, чому в реальних програмах використовують sorted() і .sort(),
   а не власні алгоритми на Python — особливо для великих обсягів даних.

5. Емпіричні дані узгоджуються з теорією: для Timsort і злиття час
   зростає близько до n log n при збільшенні розміру масиву; для вставок —
   близько до n².
"""
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Порівняння сортування злиттям, вставками та Timsort (timeit).",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="швидший режим (менші масиви, без n=50 000 для злиття/Timsort)",
    )
    args = parser.parse_args()

    if args.quick:
        sizes = SIZES_QUICK
        insertion_sizes = SIZES_QUICK
        print("Режим --quick: зменшені розміри масивів.\n")
    else:
        sizes = SIZES_FULL
        insertion_sizes = SIZES_INSERTION

    print_theory()
    print(f"Параметри timeit: repeat={REPEAT}, number={NUMBER} (мінімум з repeat прогонів)\n")

    try:
        results = run_benchmarks(sizes, insertion_sizes)
    except KeyboardInterrupt:
        print("\nПерервано користувачем.", file=sys.stderr)
        sys.exit(130)

    print_results(results, sizes)
    print_scaling(results)
    print_conclusions()


if __name__ == "__main__":
    main()
