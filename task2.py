#!/usr/bin/env python3
"""
Фрактал «сніжинка Коха».

Програма рекурсивно малює криву Коха на кожній стороні рівностороннього
трикутника, утворюючи сніжинку Коха. Рівень рекурсії задає користувач.

Використання:
    python3 task2.py [рівень_рекурсії]

Аргументи:
    рівень_рекурсії  — глибина рекурсії (0–5, за замовчуванням: 3)

Приклади:
    python3 task2.py
    python3 task2.py 4
    python3 task2.py 0

Довідка:
    python3 task2.py -h
"""

import argparse
import sys
import turtle

DEFAULT_LEVEL = 3
MAX_LEVEL = 6
SIDE_LENGTH = 300
USAGE_EXAMPLES = """
Приклади:
  python3 task2.py
      Малює сніжинку з рівнем рекурсії 3 (за замовчуванням).

  python3 task2.py 0
      Малює звичайний рівносторонній трикутник.

  python3 task2.py 5
      Деталізована сніжинка (може малюватися довше).
"""


def koch_segment(length: float, depth: int) -> None:
    """
    Рекурсивно малює один відрізок кривої Коха заданої довжини.

    На кожному рівні відрізок ділиться на три частини; середня
    замінюється рівностороннім «виступом» (кут 60°).
    """
    if depth == 0:
        turtle.forward(length)
        return

    part = length / 3
    koch_segment(part, depth - 1)
    turtle.left(60)
    koch_segment(part, depth - 1)
    turtle.right(120)
    koch_segment(part, depth - 1)
    turtle.left(60)
    koch_segment(part, depth - 1)


def draw_snowflake(side_length: float, depth: int) -> None:
    """Малює сніжинку Коха — трикутник з кривою Коха на кожній стороні."""
    for _ in range(3):
        koch_segment(side_length, depth)
        turtle.right(120)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Малює фрактал «сніжинка Коха» з заданим рівнем рекурсії.",
        epilog=USAGE_EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "level",
        nargs="?",
        type=int,
        default=DEFAULT_LEVEL,
        help=f"рівень рекурсії (0–{MAX_LEVEL}, за замовчуванням: {DEFAULT_LEVEL})",
    )
    args = parser.parse_args()

    if args.level < 0:
        print("Помилка: рівень рекурсії не може бути від'ємним.", file=sys.stderr)
        sys.exit(1)
    if args.level > MAX_LEVEL:
        print(
            f"Попередження: рівень {args.level} може малюватися дуже довго. "
            f"Рекомендовано не більше {MAX_LEVEL}.",
            file=sys.stderr,
        )

    screen = turtle.Screen()
    screen.title(f"Сніжинка Коха (рівень {args.level})")
    screen.bgcolor("white")

    t = turtle.Turtle()
    t.speed(0)
    t.color("navy")
    t.pensize(1)

    t.penup()
    t.goto(-SIDE_LENGTH / 2, -SIDE_LENGTH / (2 * 3**0.5))
    t.setheading(0)
    t.pendown()

    draw_snowflake(SIDE_LENGTH, args.level)

    t.hideturtle()
    screen.mainloop()


if __name__ == "__main__":
    main()
