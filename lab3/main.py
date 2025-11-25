import tkinter as tk
from tkinter import ttk
import math
import time
from typing import Tuple, List, Set


class Grid:
    def __init__(self, canvas, scale=30):
        self.canvas = canvas
        self.scale = scale
        self.x_offset = 0
        self.y_offset = 0
        self.numbers_size = 12
        self.created_pixels = set()
        self.points = []
        self.sleep_time = 50
        self.current_algo = "step"

        self.draw_grid()
        self.canvas.bind("<Button-1>", self.on_click)

    def draw_grid(self):
        """Отрисовка сетки и системы координат"""
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        # Определяем размеры сетки
        grid_width = width - 40
        grid_height = height - 40

        # Рисуем оси координат
        self.canvas.create_line(40, height // 2, width, height // 2, arrow=tk.LAST, width=2)  # ось X
        self.canvas.create_line(width // 2, height, width // 2, 0, arrow=tk.LAST, width=2)  # ось Y

        # Подписи осей
        self.canvas.create_text(width - 10, height // 2 - 10, text="X", font=("Arial", 12))
        self.canvas.create_text(width // 2 + 10, 10, text="Y", font=("Arial", 12))

        # Рисуем сетку и подписи
        center_x = width // 2
        center_y = height // 2

        # Вертикальные линии и подписи по X
        for i in range(-center_x // self.scale, (width - center_x) // self.scale + 1):
            x = center_x + i * self.scale
            self.canvas.create_line(x, 0, x, height, fill="lightgray", dash=(2, 2))
            if i != 0:
                self.canvas.create_text(x, center_y + 10, text=str(i), font=("Arial", 8))

        # Горизонтальные линии и подписи по Y
        for i in range(-center_y // self.scale, (height - center_y) // self.scale + 1):
            y = center_y + i * self.scale
            self.canvas.create_line(0, y, width, y, fill="lightgray", dash=(2, 2))
            if i != 0:
                self.canvas.create_text(center_x - 10, y, text=str(-i), font=("Arial", 8))

        # Ноль в центре
        self.canvas.create_text(center_x - 10, center_y + 10, text="0", font=("Arial", 8))

    def canvas_to_grid(self, x: int, y: int) -> Tuple[int, int]:
        """Преобразование координат canvas в координаты сетки"""
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        center_x = width // 2
        center_y = height // 2

        grid_x = round((x - center_x) / self.scale)
        grid_y = round((center_y - y) / self.scale)

        return grid_x, grid_y

    def grid_to_canvas(self, x: int, y: int) -> Tuple[int, int]:
        """Преобразование координат сетки в координаты canvas"""
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        center_x = width // 2
        center_y = height // 2

        canvas_x = center_x + x * self.scale
        canvas_y = center_y - y * self.scale

        return canvas_x, canvas_y

    def set_pixel(self, x: int, y: int, color="black"):
        """Установка пикселя на сетке - квадраты 100% размера ячейки"""
        canvas_x, canvas_y = self.grid_to_canvas(x, y)

        # Квадраты занимают 100% от размера ячейки сетки
        size = self.scale

        self.canvas.create_rectangle(
            canvas_x - size // 2, canvas_y - size // 2,
            canvas_x + size // 2, canvas_y + size // 2,
            fill=color, outline="darkgray", width=1
        )
        self.created_pixels.add((x, y))

    def clear_pixel(self, x: int, y: int):
        """Очистка пикселя"""
        if (x, y) in self.created_pixels:
            self.created_pixels.remove((x, y))
            self.draw_grid()
            # Восстанавливаем все пиксели кроме удаленного
            for px, py in self.created_pixels:
                self.set_pixel(px, py)

    def clear_all(self):
        """Очистка всех пикселей"""
        self.created_pixels.clear()
        self.points.clear()
        self.draw_grid()

    def on_click(self, event):
        """Обработчик клика мыши"""
        grid_x, grid_y = self.canvas_to_grid(event.x, event.y)

        # Добавляем точку
        self.points.append((grid_x, grid_y))
        self.set_pixel(grid_x, grid_y, "red")

        # Если набрано 2 точки, рисуем линию/окружность
        if len(self.points) == 2:
            start_time = self.draw_shape()
            self.points.clear()

            # Показываем время выполнения
            if start_time is not None:
                app.show_execution_time(start_time)

    def draw_shape(self):
        """Рисование фигуры в зависимости от выбранного алгоритма"""
        if len(self.points) != 2:
            return

        start, end = self.points

        if self.current_algo == "step":
            return self.step_algorithm(start, end)
        elif self.current_algo == "dda":
            return self.dda_algorithm(start, end)
        elif self.current_algo == "bresenham":
            return self.bresenham_algorithm(start, end)
        elif self.current_algo == "circle":
            return self.bresenham_circle_algorithm(start, end)

    def step_algorithm(self, start: Tuple[int, int], end: Tuple[int, int]):
        """Пошаговый алгоритм"""
        x1, y1 = start
        x2, y2 = end

        dx = x2 - x1
        dy = y2 - y1

        if abs(dx) > abs(dy):
            steps = abs(dx)
        else:
            steps = abs(dy)

        if steps == 0:
            return

        x_inc = dx / steps
        y_inc = dy / steps

        x = x1
        y = y1

        start_time = time.time()

        for i in range(steps + 1):
            self.set_pixel(round(x), round(y), "blue")
            self.canvas.update()
            if self.sleep_time > 0:
                self.canvas.after(self.sleep_time)
            x += x_inc
            y += y_inc

        end_time = time.time()
        return end_time - start_time

    def dda_algorithm(self, start: Tuple[int, int], end: Tuple[int, int]):
        """Алгоритм ЦДА (Digital Differential Analyzer)"""
        x1, y1 = start
        x2, y2 = end

        dx = x2 - x1
        dy = y2 - y1

        steps = max(abs(dx), abs(dy))

        if steps == 0:
            return

        x_inc = dx / steps
        y_inc = dy / steps

        x = x1
        y = y1

        start_time = time.time()

        for i in range(steps + 1):
            self.set_pixel(round(x), round(y), "green")
            self.canvas.update()
            if self.sleep_time > 0:
                self.canvas.after(self.sleep_time)
            x += x_inc
            y += y_inc

        end_time = time.time()
        return end_time - start_time

    def bresenham_algorithm(self, start: Tuple[int, int], end: Tuple[int, int]):
        """Алгоритм Брезенхема для отрезков"""
        x1, y1 = start
        x2, y2 = end

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)

        steep = dy > dx

        if steep:
            x1, y1 = y1, x1
            x2, y2 = y2, x2
            dx, dy = dy, dx

        if x1 > x2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1

        dx = x2 - x1
        dy = abs(y2 - y1)
        error = dx / 2
        y = y1
        y_step = 1 if y1 < y2 else -1

        start_time = time.time()

        for x in range(x1, x2 + 1):
            if steep:
                self.set_pixel(y, x, "purple")
            else:
                self.set_pixel(x, y, "purple")

            self.canvas.update()
            if self.sleep_time > 0:
                self.canvas.after(self.sleep_time)

            error -= dy
            if error < 0:
                y += y_step
                error += dx

        end_time = time.time()
        return end_time - start_time

    def bresenham_circle_algorithm(self, start: Tuple[int, int], end: Tuple[int, int]):
        """Алгоритм Брезенхема для окружности"""
        x1, y1 = start
        x2, y2 = end

        # Вычисляем радиус
        dx = x2 - x1
        dy = y2 - y1
        radius = int(math.sqrt(dx * dx + dy * dy))

        x = 0
        y = radius
        d = 3 - 2 * radius

        start_time = time.time()

        def draw_circle_points(xc, yc, x, y):
            points = [
                (xc + x, yc + y), (xc - x, yc + y),
                (xc + x, yc - y), (xc - x, yc - y),
                (xc + y, yc + x), (xc - y, yc + x),
                (xc + y, yc - x), (xc - y, yc - x)
            ]
            for px, py in points:
                self.set_pixel(px, py, "orange")

        draw_circle_points(x1, y1, x, y)
        self.canvas.update()
        if self.sleep_time > 0:
            self.canvas.after(self.sleep_time)

        while y >= x:
            x += 1
            if d > 0:
                y -= 1
                d = d + 4 * (x - y) + 10
            else:
                d = d + 4 * x + 6

            draw_circle_points(x1, y1, x, y)
            self.canvas.update()
            if self.sleep_time > 0:
                self.canvas.after(self.sleep_time)

        end_time = time.time()
        return end_time - start_time

    def set_scale(self, scale):
        """Установка масштаба"""
        self.scale = scale
        self.clear_all()

    def set_sleep_time(self, sleep_time):
        """Установка времени задержки"""
        self.sleep_time = sleep_time

    def set_algorithm(self, algo):
        """Установка алгоритма"""
        self.current_algo = algo


class RasterizationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Алгоритмы растеризации - квадраты 100% размера")
        self.root.geometry("900x700")

        self.setup_ui()

    def setup_ui(self):
        """Создание интерфейса"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Панель управления
        control_frame = ttk.LabelFrame(main_frame, text="Управление", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # Выбор алгоритма
        algo_frame = ttk.Frame(control_frame)
        algo_frame.pack(fill=tk.X, pady=5)

        ttk.Label(algo_frame, text="Алгоритм:").pack(side=tk.LEFT)

        self.algo_var = tk.StringVar(value="step")
        algorithms = [
            ("Пошаговый", "step"),
            ("ЦДА", "dda"),
            ("Брезенхем (отрезок)", "bresenham"),
            ("Брезенхем (окружность)", "circle")
        ]

        for text, value in algorithms:
            ttk.Radiobutton(algo_frame, text=text, variable=self.algo_var,
                            value=value, command=self.on_algorithm_change).pack(side=tk.LEFT, padx=5)

        # Настройки
        settings_frame = ttk.Frame(control_frame)
        settings_frame.pack(fill=tk.X, pady=5)

        # Масштаб
        ttk.Label(settings_frame, text="Масштаб:").grid(row=0, column=0, sticky=tk.W)
        self.scale_var = tk.IntVar(value=30)
        scale_slider = ttk.Scale(settings_frame, from_=20, to=80, variable=self.scale_var,
                                 orient=tk.HORIZONTAL, command=self.on_scale_change)
        scale_slider.grid(row=0, column=1, sticky=tk.EW, padx=5)
        self.scale_label = ttk.Label(settings_frame, text="30")
        self.scale_label.grid(row=0, column=2, padx=5)

        # Скорость анимации
        ttk.Label(settings_frame, text="Скорость:").grid(row=1, column=0, sticky=tk.W)
        self.speed_var = tk.IntVar(value=50)
        speed_slider = ttk.Scale(settings_frame, from_=0, to=200, variable=self.speed_var,
                                 orient=tk.HORIZONTAL, command=self.on_speed_change)
        speed_slider.grid(row=1, column=1, sticky=tk.EW, padx=5)
        self.speed_label = ttk.Label(settings_frame, text="50 мс")
        self.speed_label.grid(row=1, column=2, padx=5)

        settings_frame.columnconfigure(1, weight=1)

        # Кнопки управления
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(button_frame, text="Очистить", command=self.clear_canvas).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Тестировать", command=self.run_tests).pack(side=tk.LEFT, padx=5)

        # Холст для рисования
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=1, highlightbackground="gray")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Информационная панель
        info_frame = ttk.LabelFrame(main_frame, text="Информация", padding=5)
        info_frame.pack(fill=tk.X, pady=(10, 0))

        self.info_label = ttk.Label(info_frame, text="Выберите алгоритм и кликните по двум точкам на холсте")
        self.info_label.pack(fill=tk.X)

        # Панель времени выполнения
        self.time_label = ttk.Label(info_frame, text="Время выполнения: -", foreground="blue")
        self.time_label.pack(fill=tk.X)

        # Создаем сетку
        self.grid = Grid(self.canvas)

        # Обновляем холст при изменении размера
        self.canvas.bind("<Configure>", lambda e: self.grid.draw_grid())

    def on_algorithm_change(self):
        """Обработчик изменения алгоритма"""
        self.grid.set_algorithm(self.algo_var.get())
        algorithms = {
            "step": "Пошаговый алгоритм",
            "dda": "Алгоритм ЦДА (Digital Differential Analyzer)",
            "bresenham": "Алгоритм Брезенхема для отрезков",
            "circle": "Алгоритм Брезенхема для окружности"
        }
        self.info_label.config(text=f"Выбран: {algorithms[self.algo_var.get()]}. Кликните по двум точкам.")

    def on_scale_change(self, value):
        """Обработчик изменения масштаба"""
        scale = int(float(value))
        self.scale_label.config(text=str(scale))
        self.grid.set_scale(scale)

    def on_speed_change(self, value):
        """Обработчик изменения скорости"""
        speed = int(float(value))
        self.speed_label.config(text=f"{speed} мс")
        self.grid.set_sleep_time(speed)

    def clear_canvas(self):
        """Очистка холста"""
        self.grid.clear_all()
        self.info_label.config(text="Холст очищен")
        self.time_label.config(text="Время выполнения: -")

    def show_execution_time(self, execution_time):
        """Показать время выполнения"""
        self.time_label.config(text=f"Время выполнения: {execution_time * 1000:.2f} мс")

    def run_tests(self):
        """Запуск тестов производительности"""
        test_cases = [
            ((0, 0), (20, 15)),
            ((-10, -10), (10, 10)),
            ((5, 15), (15, 5)),
            ((0, 0), (0, 20)),
            ((0, 0), (100, 100)),
            ((0, 0), (50, 50))
        ]

        algorithms = {
            "step": ("Пошаговый", self.grid.step_algorithm),
            "dda": ("ЦДА", self.grid.dda_algorithm),
            "bresenham": ("Брезенхем", self.grid.bresenham_algorithm),
            "circle": ("Брезенхем (окр)", self.grid.bresenham_circle_algorithm)
        }

        results = []

        for algo_name, (algo_desc, algo_func) in algorithms.items():
            total_time = 0
            self.grid.set_algorithm(algo_name)

            for start, end in test_cases:
                # Временно отключаем анимацию для тестов
                original_sleep = self.grid.sleep_time
                self.grid.set_sleep_time(0)

                execution_time = algo_func(start, end)
                if execution_time:
                    total_time += execution_time

                self.grid.set_sleep_time(original_sleep)
                self.grid.clear_all()

            avg_time = total_time / len(test_cases) if test_cases else 0
            results.append(f"{algo_desc}: {avg_time * 1000:.2f} мс")

        self.info_label.config(text="Тесты завершены. " + " | ".join(results))


if __name__ == "__main__":
    root = tk.Tk()
    app = RasterizationApp(root)
    root.mainloop()