
import tkinter as tk
import random


class TowerGame:
    WIDTH = 800
    HEIGHT = 600

    BLOCK_HEIGHT = 24
    BASE_Y = 520
    MIN_WIDTH = 8

    COLORS = [
        "#38bdf8",
        "#818cf8",
        "#a78bfa",
        "#f472b6",
        "#fb7185",
        "#fbbf24",
        "#34d399",
        "#2dd4bf"
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("Башенька")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#0f172a")

        self.canvas = tk.Canvas(
            root,
            width=self.WIDTH,
            height=self.HEIGHT,
            bg="#0f172a",
            highlightthickness=0
        )
        self.canvas.pack()

        self.canvas.focus_set()

        self.root.bind("<KeyPress>", self.on_key)
        self.root.bind("<KeyRelease-space>", self.on_space_release)
        self.canvas.bind("<Button-1>", self.on_click)

        self.best_score = 0
        self.space_pressed = False

        self.stars = [
            (
                random.randint(0, self.WIDTH),
                random.randint(0, self.HEIGHT),
                random.choice([1, 2, 3])
            )
            for _ in range(65)
        ]

        self.restart()
        self.update()

    def restart(self):
        self.tower = [
            (330, 140, "#38bdf8")
        ]

        self.current_width = 140
        self.current_x = 0
        self.direction = 1

        self.speed = 4
        self.score = 0

        self.game_over = False
        self.debris = []

        self.banner = ""
        self.banner_ticks = 0

    def get_camera_offset(self):
        active_y = (
            self.BASE_Y
            - (len(self.tower) + 1) * self.BLOCK_HEIGHT
        )

        return max(0, 160 - active_y)

    def get_block_color(self):
        return self.COLORS[self.score % len(self.COLORS)]

    def on_key(self, event):
        key = event.keysym.lower()

        if key == "space":
            if not self.space_pressed:
                self.space_pressed = True

                if self.game_over:
                    self.restart()
                else:
                    self.place_block()

        elif key == "r":
            self.restart()

    def on_space_release(self, event):
        self.space_pressed = False

    def on_click(self, event):
        if self.game_over:
            self.restart()
        else:
            self.place_block()

    def create_debris(self, left, right, block_y, color):
        if left > 0:
            self.debris.append({
                "x": self.current_x,
                "y": block_y,
                "w": left,
                "h": self.BLOCK_HEIGHT,
                "vx": -2,
                "vy": -1,
                "color": color
            })

        if right > 0:
            self.debris.append({
                "x": self.current_x + self.current_width - right,
                "y": block_y,
                "w": right,
                "h": self.BLOCK_HEIGHT,
                "vx": 2,
                "vy": -1,
                "color": color
            })

    def place_block(self):
        if self.game_over:
            return

        previous_x, previous_width, _ = self.tower[-1]

        current_left = self.current_x
        current_right = self.current_x + self.current_width

        previous_left = previous_x
        previous_right = previous_x + previous_width

        overlap_left = max(current_left, previous_left)
        overlap_right = min(current_right, previous_right)

        new_width = overlap_right - overlap_left

        if new_width < self.MIN_WIDTH:
            self.game_over = True
            self.best_score = max(self.best_score, self.score)
            return

        lost_left = overlap_left - current_left
        lost_right = current_right - overlap_right

        color = self.get_block_color()
        camera = self.get_camera_offset()

        block_y = (
            self.BASE_Y
            - len(self.tower) * self.BLOCK_HEIGHT
            - camera
        )

        self.create_debris(
            lost_left,
            lost_right,
            block_y,
            color
        )

        # Проверка точности установки
        if lost_left <= 3 and lost_right <= 3:
            self.banner = "ИДЕАЛЬНО!"
            self.banner_ticks = 35

        self.tower.append((
            overlap_left,
            new_width,
            color
        ))

        self.current_width = new_width
        self.score += 1

        self.best_score = max(
            self.best_score,
            self.score
        )

        # Увеличиваем скорость
        self.speed = min(10.5, 4 + self.score * 0.22)

        # Следующий блок начинает движение с края
        self.current_x = 0
        self.direction = 1

    def update_debris(self):
        alive = []

        for part in self.debris:
            part["x"] += part["vx"]
            part["y"] += part["vy"]

            part["vy"] += 0.35

            if part["y"] < self.HEIGHT + 50:
                alive.append(part)

        self.debris = alive

    def draw_background(self):
        self.canvas.create_rectangle(
            0, 0, self.WIDTH, self.HEIGHT,
            fill="#0f172a",
            outline=""
        )

        # Звёзды
        for x, y, size in self.stars:
            self.canvas.create_oval(
                x, y,
                x + size, y + size,
                fill="#475569",
                outline=""
            )

        # Декоративный горизонт
        self.canvas.create_rectangle(
            0, self.BASE_Y,
            self.WIDTH, self.HEIGHT,
            fill="#172554",
            outline=""
        )

        # Пол
        self.canvas.create_rectangle(
            0, self.BASE_Y,
            self.WIDTH, self.BASE_Y + 8,
            fill="#334155",
            outline=""
        )

        for x in range(0, self.WIDTH, 40):
            self.canvas.create_line(
                x, self.BASE_Y + 8,
                x - 20, self.HEIGHT,
                fill="#1e3a5f"
            )

    def draw_tower(self):
        camera = self.get_camera_offset()

        for index, (x, width, color) in enumerate(self.tower):
            y = (
                self.BASE_Y
                - (index + 1) * self.BLOCK_HEIGHT
                - camera
            )

            self.canvas.create_rectangle(
                x, y,
                x + width, y + self.BLOCK_HEIGHT,
                fill=color,
                outline="#e2e8f0",
                width=1
            )

            self.canvas.create_line(
                x + 3, y + 3,
                x + width - 3, y + 3,
                fill="#ffffff",
                width=2
            )

    def draw_moving_block(self):
        if self.game_over:
            return

        camera = self.get_camera_offset()

        y = (
            self.BASE_Y
            - (len(self.tower) + 1) * self.BLOCK_HEIGHT
            - camera
        )

        color = self.get_block_color()

        self.canvas.create_rectangle(
            self.current_x,
            y,
            self.current_x + self.current_width,
            y + self.BLOCK_HEIGHT,
            fill=color,
            outline="#ffffff",
            width=2
        )

        self.canvas.create_line(
            self.current_x + 3,
            y + 4,
            self.current_x + self.current_width - 3,
            y + 4,
            fill="#ffffff",
            width=2
        )

    def draw_debris(self):
        for part in self.debris:
            self.canvas.create_rectangle(
                part["x"],
                part["y"],
                part["x"] + part["w"],
                part["y"] + part["h"],
                fill=part["color"],
                outline=""
            )

    def draw_hud(self):
        self.canvas.create_text(
            400, 35,
            text="БАШЕНЬКА",
            fill="#f8fafc",
            font=("Arial", 26, "bold")
        )

        self.canvas.create_text(
            130, 90,
            text=f"СЧЁТ: {self.score}",
            fill="#38bdf8",
            font=("Arial", 17, "bold")
        )

        self.canvas.create_text(
            400, 90,
            text=f"РЕКОРД: {self.best_score}",
            fill="#fbbf24",
            font=("Arial", 17, "bold")
        )

        self.canvas.create_text(
            670, 90,
            text=f"СКОРОСТЬ: {self.speed:.1f}",
            fill="#a78bfa",
            font=("Arial", 14, "bold")
        )

        self.canvas.create_text(
            400, 120,
            text="ПРОБЕЛ или ЛКМ — поставить блок",
            fill="#94a3b8",
            font=("Arial", 12)
        )

        if self.banner_ticks > 0:
            self.canvas.create_text(
                400, 175,
                text=self.banner,
                fill="#fbbf24",
                font=("Arial", 22, "bold")
            )

            self.banner_ticks -= 1

    def draw_game_over(self):
        self.canvas.create_rectangle(
            150, 190,
            650, 410,
            fill="#111827",
            outline="#475569",
            width=3
        )

        self.canvas.create_text(
            400, 240,
            text="БАШНЯ УПАЛА!",
            fill="#fb7185",
            font=("Arial", 30, "bold")
        )

        self.canvas.create_text(
            400, 295,
            text=f"Твой результат: {self.score}",
            fill="#f8fafc",
            font=("Arial", 20)
        )

        self.canvas.create_text(
            400, 330,
            text=f"Рекорд: {self.best_score}",
            fill="#fbbf24",
            font=("Arial", 17, "bold")
        )

        self.canvas.create_text(
            400, 375,
            text="ПРОБЕЛ / R / КЛИК — ИГРАТЬ СНОВА",
            fill="#38bdf8",
            font=("Arial", 13, "bold")
        )

    def draw(self):
        self.canvas.delete("all")

        self.draw_background()
        self.draw_tower()
        self.draw_moving_block()
        self.draw_debris()
        self.draw_hud()

        if self.game_over:
            self.draw_game_over()

    def update(self):
        if not self.game_over:
            self.current_x += self.speed * self.direction

            if self.current_x + self.current_width >= self.WIDTH:
                self.current_x = self.WIDTH - self.current_width
                self.direction = -1

            elif self.current_x <= 0:
                self.current_x = 0
                self.direction = 1

        self.update_debris()
        self.draw()

        self.root.after(16, self.update)


if __name__ == "__main__":
    window = tk.Tk()
    game = TowerGame(window)
    window.mainloop()
