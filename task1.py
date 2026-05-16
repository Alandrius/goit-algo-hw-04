#!/usr/bin/env python3
"""
Сортування файлів за розширенням.

Програма рекурсивно обходить вихідну директорію, копіює всі файли
у директорію призначення та розкладає їх по підтеках за розширенням
(наприклад, .txt -> dist/txt/, .jpg -> dist/jpg/).

Використання:
    python3 task1.py <вихідна_директорія> [директорія_призначення]

Або (після chmod +x task1.py):
    ./task1.py <вихідна_директорія> [директорія_призначення]

Аргументи:
    вихідна_директорія      — шлях до теки з файлами для обробки
    директорія_призначення  — куди копіювати (за замовчуванням: dist)

Приклади:
    python3 task1.py ./photos
    python3 task1.py ./photos ./sorted
    python3 task1.py /home/user/documents

Довідка:
    python3 task1.py -h
    python3 task1.py --help
"""

import argparse
import shutil
import sys
from pathlib import Path

USAGE_EXAMPLES = """
Приклади:
  python3 task1.py ./photos
      Копіює файли з ./photos у теку dist (за замовчуванням).

  python3 task1.py ./photos ./sorted
      Копіює файли з ./photos у теку ./sorted.

  python3 task1.py /home/user/documents
      Обробляє абсолютний шлях; результат у ./dist.

На Linux часто немає команди python — використовуйте python3.
"""


def get_extension_subdir(file_path: Path) -> str:
    """Повертає назву піддиректорії на основі розширення файлу."""
    suffix = file_path.suffix
    if suffix:
        return suffix.lstrip(".").lower() or "no_extension"
    return "no_extension"


def get_unique_dest_path(dest_dir: Path, filename: str) -> Path:
    """Повертає унікальний шлях, якщо файл з такою назвою вже існує."""
    dest_path = dest_dir / filename
    if not dest_path.exists():
        return dest_path

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def copy_file(file_path: Path, dest_root: Path) -> None:
    """Копіює файл у піддиректорію призначення за його розширенням."""
    subdir_name = get_extension_subdir(file_path)
    dest_dir = dest_root / subdir_name
    dest_dir.mkdir(parents=True, exist_ok=True)

    dest_file = get_unique_dest_path(dest_dir, file_path.name)
    shutil.copy2(file_path, dest_file)
    print(f"Скопійовано: {file_path} -> {dest_file}")


def process_directory(source: Path, dest: Path) -> None:
    """
    Рекурсивно обходить директорію source.
    Для кожного файлу викликає копіювання у відсортовану структуру dest.
    """
    try:
        entries = list(source.iterdir())
    except PermissionError as exc:
        print(f"Помилка доступу до директорії {source}: {exc}", file=sys.stderr)
        return
    except OSError as exc:
        print(f"Помилка читання директорії {source}: {exc}", file=sys.stderr)
        return

    for entry in entries:
        try:
            if entry.is_dir():
                process_directory(entry, dest)
            elif entry.is_file():
                copy_file(entry, dest)
        except PermissionError as exc:
            print(f"Помилка доступу до {entry}: {exc}", file=sys.stderr)
        except OSError as exc:
            print(f"Помилка обробки {entry}: {exc}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Рекурсивно копіює файли та сортує їх за розширенням.",
        epilog=USAGE_EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Шлях до вихідної директорії",
    )
    parser.add_argument(
        "dest",
        nargs="?",
        type=Path,
        default=Path("dist"),
        help="Шлях до директорії призначення (за замовчуванням: dist)",
    )
    args = parser.parse_args()

    source: Path = args.source.resolve()
    dest: Path = args.dest.resolve()

    if not source.exists():
        print(f"Помилка: вихідна директорія не існує: {source}", file=sys.stderr)
        sys.exit(1)

    if not source.is_dir():
        print(f"Помилка: {source} не є директорією", file=sys.stderr)
        sys.exit(1)

    try:
        dest.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"Помилка створення директорії призначення {dest}: {exc}", file=sys.stderr)
        sys.exit(1)

    process_directory(source, dest)
    print(f"\nГотово. Файли відсортовано у: {dest}")


if __name__ == "__main__":
    main()
