"""
Simple Snake game with Tkinter GUI

Usage:
    python snake_game.py

Features:
- Arrow key controls
- Pause/Resume (P)
- Restart (R)
- Scoring and high-score saved to file
- Multiple speeds
- Wrap-around behaviour (configurable)

"""
import tkinter as tk
import random
import json
import os
import sys

# Configuration
CELL_SIZE = 20
GRID_WIDTH = 28
GRID_HEIGHT = 20
WINDOW_WIDTH = CELL_SIZE * GRID_WIDTH
WINDOW_HEIGHT = CELL_SIZE * GRID_HEIGHT
INITIAL_SNAKE_LENGTH = 4
GAME_TICK_MS = 100  # base speed (lower is faster)
HIGH_SCORE_FILE = os.path.join(os.path.dirname(__file__), "snake_highscore.json")

# Colors
# background and pink-themed snake colors
BG_COLOR = "#111827"
# body: pale pink gradients used for the snake body; HEAD_COLOR is a stronger pink
PINK_SHADES = ["#ffd6e0", "#ffb6c1", "#ff97ad", "#ff7498", "#ff4a8b"]
CELL_COLOR = PINK_SHADES[1]
HEAD_COLOR = "#ff2d6f"  # deeper vivid pink for head
FOOD_COLOR = "#f97316"  # keep food orange for contrast
TEXT_COLOR = "#e5e7eb"


class SnakeGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Snake — Tkinter Edition")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack()

        self.info_label = tk.Label(self, text="Press arrows to move — P pause, R restart", fg=TEXT_COLOR, bg=BG_COLOR)
        self.info_label.pack(fill="x")

        self.speed_var = tk.IntVar(value=1)

        speed_frame = tk.Frame(self)
        speed_frame.pack(fill="x", padx=6, pady=4)
        tk.Label(speed_frame, text="Speed:", fg=TEXT_COLOR, bg=BG_COLOR).pack(side=tk.LEFT)
        tk.Radiobutton(speed_frame, text="Easy", variable=self.speed_var, value=1, fg=TEXT_COLOR, bg=BG_COLOR, selectcolor=BG_COLOR, indicatoron=0, width=8, borderwidth=0).pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(speed_frame, text="Normal", variable=self.speed_var, value=2, fg=TEXT_COLOR, bg=BG_COLOR, selectcolor=BG_COLOR, indicatoron=0, width=8, borderwidth=0).pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(speed_frame, text="Hard", variable=self.speed_var, value=3, fg=TEXT_COLOR, bg=BG_COLOR, selectcolor=BG_COLOR, indicatoron=0, width=8, borderwidth=0).pack(side=tk.LEFT, padx=2)

        self.bind_all("<Key>", self.on_key)

        # game state
        self.reset_game()

        self.after_id = None
        self.running = True
        self.pause = False

        # Try to load high score
        self.high_score = self.load_high_score()

        # draw initial
        self.draw()
        self.start_loop()

    def reset_game(self):
        mid_x = GRID_WIDTH // 2
        mid_y = GRID_HEIGHT // 2
        self.snake = [(mid_x - i, mid_y) for i in range(INITIAL_SNAKE_LENGTH)]
        self.direction = (1, 0)  # moving right
        self.next_direction = self.direction
        self.place_food()
        self.score = 0
        self.game_over = False

    def place_food(self):
        # place food not colliding with snake
        free_cells = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT) if (x, y) not in self.snake]
        if not free_cells:
            self.food = None
            return
        self.food = random.choice(free_cells)

    def load_high_score(self):
        try:
            if os.path.exists(HIGH_SCORE_FILE):
                with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as f:
                    o = json.load(f)
                    return int(o.get("high_score", 0))
        except Exception:
            pass
        return 0

    def save_high_score(self):
        try:
            cur = max(self.high_score, self.score)
            with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as f:
                json.dump({"high_score": cur}, f)
        except Exception:
            pass

    def set_speed_delay(self):
        # speed_var 1->slow 2->normal 3->fast
        base = GAME_TICK_MS
        if self.speed_var.get() == 1:
            return base + 60
        elif self.speed_var.get() == 2:
            return base
        else:
            return max(20, base - 40)

    def start_loop(self):
        if self.after_id:
            self.after_cancel(self.after_id)
        delay = self.set_speed_delay()
        self.after_id = self.after(delay, self.game_tick)

    def game_tick(self):
        if self.pause or self.game_over or not self.running:
            self.start_loop()
            return

        dx, dy = self.next_direction
        # prevent reversing directly
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.direction = (dx, dy)

        head_x, head_y = self.snake[0]
        new_x = head_x + self.direction[0]
        new_y = head_y + self.direction[1]

        # check collision with walls (no wrap-around) - wall collision ends the game
        if new_x < 0 or new_x >= GRID_WIDTH or new_y < 0 or new_y >= GRID_HEIGHT:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            self.draw()
            return

        new_head = (new_x, new_y)

        # check collision with self
        if new_head in self.snake:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            self.draw()
            return

        # move
        self.snake.insert(0, new_head)

        if self.food and new_head == self.food:
            self.score += 1
            self.place_food()
        else:
            self.snake.pop()

        self.draw()
        self.start_loop()

    def on_key(self, event):
        key = event.keysym
        if key in ("Up", "w", "W"):
            self.next_direction = (0, -1)
        elif key in ("Down", "s", "S"):
            self.next_direction = (0, 1)
        elif key in ("Left", "a", "A"):
            self.next_direction = (-1, 0)
        elif key in ("Right", "d", "D"):
            self.next_direction = (1, 0)
        elif key in ("p", "P"):
            self.toggle_pause()
        elif key in ("r", "R"):
            self.restart()

    def toggle_pause(self):
        self.pause = not self.pause
        self.info_label.config(text=("Paused — press P to resume" if self.pause else "Press arrows to move — P pause, R restart"))

    def restart(self):
        self.reset_game()
        self.pause = False
        self.game_over = False
        self.info_label.config(text="Press arrows to move — P pause, R restart")
        # Ensure the game loop is running again so the snake starts moving
        self.draw()
        self.start_loop()

    def draw_cell(self, xy, color):
        x, y = xy
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        return self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#0f172a")

    def draw(self):
        self.canvas.delete("all")

        # draw food
        if self.food:
            self.draw_cell(self.food, FOOD_COLOR)

        # draw snake with gradient shades of pink for the body and a distinct head color
        for idx, pos in enumerate(self.snake):
            if idx == 0:
                color = HEAD_COLOR
            else:
                # pick a body shade depending on the segment index so the snake shows variation
                shade_idx = min(len(PINK_SHADES) - 1, (idx - 1) % len(PINK_SHADES))
                color = PINK_SHADES[shade_idx]
            self.draw_cell(pos, color)

        # overlay text
        score_text = f"Score: {self.score}  High-score: {self.high_score}"
        if self.game_over:
            msg = "Game Over — press R to restart"
            self.canvas.create_text(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 10, text=msg, fill=TEXT_COLOR, font=("Consolas", 24, "bold"))

        self.canvas.create_text(8, 8, anchor="nw", text=score_text, fill=TEXT_COLOR, font=("Consolas", 12))


if __name__ == "__main__":
    app = SnakeGame()
    app.mainloop()
