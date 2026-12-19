"""Вікно останніх звернень до списку записів.

Модуль рахує, скільки записів бачили останні читачі, і раз на кілька звернень
віддає середнє. Потрібен для майбутньої сторінки статистики: там хочуть бачити,
наскільки великі списки просять клієнти, не зберігаючи кожен запит окремо.

Вікно живе в памʼяті процесу. Раз на зміну (дефолт девʼяносто секунд) воно
оновлюється, бо значення з попередньої зміни вже не описують поточне
навантаження.
"""

from __future__ import annotations

import time

# Скільки секунд вікно вважається свіжим.
WINDOW_SECONDS = 90

# Кожне яке звернення віддає середнє. Проміжні лише накопичують значення, щоб
# не рахувати суму на кожен запит.
SAMPLE_EVERY = 3


class RecentWindow:
    def __init__(self) -> None:
        self._started = time.monotonic()
        self._total = 0
        self._calls = 0

    def observe(self, count: int) -> float | None:
        """На кожному третьому виклику повернути середнє за поточне вікно."""
        now = time.monotonic()
        if now - self._started >= WINDOW_SECONDS:
            self._started = now
            self._total = 0
            self._calls = 0

        self._total += count
        self._calls += 1
        if self._calls % SAMPLE_EVERY:
            return None
        return round(self._total / self._calls, 2)


window = RecentWindow()
