"""Змейка — управление стрелками на клавиатуре.

Требуется только стандартная библиотека (tkinter).
Соберите .exe командой:  pyinstaller --onefile --noconsole main.py
"""

import random
import tkinter as tk

CELL = 20                 # размер клетки в пикселях
COLS = 30                 # поле по горизонтали
ROWS = 22                 # поле по вертикали
WIDTH = COLS * CELL
HEIGHT = ROWS * CELL
START_SPEED = 140         # мс между шагами, меньше = быстрее
MIN_SPEED = 60
SPEED_STEP = 3            # ускорение за каждое съеденное яблоко


class SnakeGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                background="#111111", highlightthickness=0)
        self.canvas.pack()

        self.direction = (1, 0)   # вправо
        self.next_direction = self.direction
        self.after_id = None
        self.score = 0
        self.speed = START_SPEED

        self.reset()
        self._bind_keys()
        self._draw_hud()
        self._tick()

    # ---------- логика ----------
    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx - i, cy) for i in range(3)]  # голова первая
        self.direction = (1, 0)
        self.next_direction = self.direction
        self.score = 0
        self.speed = START_SPEED
        self.game_over = False
        self.food = self._spawn_food()

    def _spawn_food(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in self.snake]
        return random.choice(free)

    def _bind_keys(self):
        keys = {
            "Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0),
            "w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0),
        }
        for key, d in keys.items():
            self.root.bind(key, lambda _e, dd=d: self._set_direction(dd))
        self.root.bind("space", self._restart)

    def _set_direction(self, new_dir):
        dx, dy = new_dir
        cdx, cdy = self.direction
        # запрет разворота на 180 градусов
        if (dx, dy) != (-cdx, -cdy):
            self.next_direction = (dx, dy)

    def _step(self):
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        dx, dy = self.direction
        nx, ny = hx + dx, hy + dy

        # столкновение со стеной
        if not (0 <= nx < COLS and 0 <= ny < ROWS):
            self.game_over = True
            return

        new_head = (nx, ny)
        ate = new_head == self.food

        # столкновение с собой (хвост сдвинется, поэтому его исключаем,
        # если не съели яблоко)
        body = self.snake[:-1] if not ate else self.snake
        if new_head in body:
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        if ate:
            self.score += 1
            self.speed = max(MIN_SPEED, self.speed - SPEED_STEP)
            self.food = self._spawn_food()
        else:
            self.snake.pop()

    # ---------- отрисовка ----------
    def _rect(self, x, y, color):
        self.canvas.create_rectangle(x * CELL + 1, y * CELL + 1,
                                     (x + 1) * CELL - 1, (y + 1) * CELL - 1,
                                     fill=color, outline="")

    def _draw(self):
        self.canvas.delete("all")
        self._rect(*self.food, "#e74c3c")
        for i, (x, y) in enumerate(self.snake):
            color = "#2ecc71" if i else "#27ae60"
            self._rect(x, y, color)
        self._draw_hud()
        if self.game_over:
            self.canvas.create_text(WIDTH / 2, HEIGHT / 2 - 14,
                                    text="ИГРА ОКОНЧЕНА", fill="#ecf0f1",
                                    font=("Segoe UI", 26, "bold"))
            self.canvas.create_text(WIDTH / 2, HEIGHT / 2 + 20,
                                    text=f"Счёт: {self.score}   Пробел — заново",
                                    fill="#bdc3c7", font=("Segoe UI", 13))

    def _draw_hud(self):
        self.canvas.create_text(8, 8, anchor="nw",
                                text=f"Счёт: {self.score}",
                                fill="#ecf0f1", font=("Consolas", 12, "bold"))

    # ---------- игровой цикл ----------
    def _tick(self):
        if self.game_over:
            self._draw()
            return
        self._step()
        self._draw()
        self.after_id = self.root.after(self.speed, self._tick)

    def _restart(self, _event=None):
        if self.game_over:
            self.reset()
            self._draw()
            self._tick()


def main():
    root = tk.Tk()
    root.title("Змейка")
    root.resizable(False, False)
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
