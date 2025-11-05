import tkinter as tk
from tkinter import ttk, colorchooser
import colorsys


class Color:
    def __init__(self, color_name):
        self.color_name = color_name

    def to_rgb(self):
        return RGB(0, 0, 0)

    def from_rgb(self, rgb):
        pass


class RGB(Color):
    def __init__(self, r, g, b):
        super().__init__('rgb')
        self.r = r
        self.g = g
        self.b = b

        # Обработка отрицательных значений
        while self.r < 0:
            self.r += 255
        while self.g < 0:
            self.g += 255
        while self.b < 0:
            self.b += 255

        self.slider = {
            "r": [0, 255, 1],
            "g": [0, 255, 1],
            "b": [0, 255, 1]
        }

    def from_rgb(self, rgb):
        self.r = round(rgb.r)
        self.g = round(rgb.g)
        self.b = round(rgb.b)

    def to_rgb(self):
        return self


class CMYK(Color):
    def __init__(self, c, m, y, k):
        super().__init__("cmyk")
        self.c = c
        self.m = m
        self.y = y
        self.k = k
        self.slider = {
            "c": [0, 100, 0.001],
            "m": [0, 100, 0.001],
            "y": [0, 100, 0.001],
            "k": [0, 100, 0.001]
        }

    def to_rgb(self):
        c = self.c / 100
        m = self.m / 100
        y = self.y / 100
        k = self.k / 100

        return RGB(
            255 * (1 - c) * (1 - k),
            255 * (1 - m) * (1 - k),
            255 * (1 - y) * (1 - k)
        )

    def from_rgb(self, rgb):
        r = rgb.r / 255
        g = rgb.g / 255
        b = rgb.b / 255
        k = min(1, 1 - max(r, g, b))
        if (1 - k) == 0:
            c = 0
            m = 0
            y = 0
        else:
            c = (1 - r - k) / (1 - k)
            m = (1 - g - k) / (1 - k)
            y = (1 - b - k) / (1 - k)


        self.c = round(c * 100, 3)
        self.m = round(m * 100, 3)
        self.y = round(y * 100, 3)
        self.k = round(k * 100, 3)


class HSV(Color):
    def __init__(self, h, s, v):
        super().__init__("hsv")
        self.h = h
        self.s = s
        self.v = v
        self.slider = {
            "h": [0, 360, 1],
            "s": [0, 100, 0.001],  # Изменен шаг на 0.001 для тысячных
            "v": [0, 100, 0.001]   # Изменен шаг на 0.001 для тысячных
        }

    def to_rgb(self):
        s = self.s / 100
        v = self.v / 100

        if s == 0:
            return RGB(v * 255, v * 255, v * 255)


        h = self.h / 60.0
        sector = int(h)
        f = h - sector

        p = v * (1 - s)
        q = v * (1 - s * f)
        t = v * (1 - s * (1 - f))


        rgb_map = [
            (v, t, p),
            (q, v, p),
            (p, v, t),
            (p, q, v),
            (t, p, v),
            (v, p, q)
        ]

        r, g, b = rgb_map[sector % 6]
        return RGB(r * 255, g * 255, b * 255)

    def from_rgb(self, rgb):
        r = rgb.r / 255
        g = rgb.g / 255
        b = rgb.b / 255
        h, s, v = colorsys.rgb_to_hsv(r, g, b)

        # Конвертируех
        self.h = round(h * 360)
        self.s = round(s * 100, 3)
        self.v = round(v * 100, 3)


class ColorConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Color Converter")
        self.root.geometry("1280x1024")

        # Инициализация глобального цвета и цветовых моделей
        self.global_color = RGB(128, 128, 128)  # Начальный цвет - серый
        self.rgb = RGB(128, 128, 128)
        self.hsv = HSV(0, 0, 50)
        self.cmyk = CMYK(0, 0, 0, 50)

        self.rgb.from_rgb(self.global_color)
        self.hsv.from_rgb(self.rgb)
        self.cmyk.from_rgb(self.rgb)

        self.tied_fields = []
        self.updating = False

        self.create_widgets()
        self.update_all()

    def create_widgets(self):
        # Основной фрейм для всех элементов управления
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Превью цвета вверху
        self.color_preview = tk.Label(main_frame, text='Color Preview', relief='solid',
                                      width=30, height=3, font=('Arial', 14))
        self.color_preview.pack(pady=10)

        # Фрейм для кнопок выбора цвета
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill='x', pady=5)

        # Кнопка выбора цвета из палитры
        self.palette_button = ttk.Button(
            buttons_frame,
            text="🎨 Выбрать из палитры",
            command=self.choose_from_palette,
            width=20
        )
        self.palette_button.pack(side='left', padx=5)

        # Hex селектор цвета
        selector_frame = ttk.Frame(main_frame)
        selector_frame.pack(fill='x', pady=10)

        ttk.Label(selector_frame, text='Hex:', font=('Arial', 10)).pack(side='left')
        self.selector_var = tk.StringVar()
        self.selector_entry = ttk.Entry(selector_frame, textvariable=self.selector_var,
                                        width=10, font=('Arial', 10))
        self.selector_entry.pack(side='left', padx=5)
        self.selector_entry.bind('<KeyRelease>', self.on_selector_change)

        # Фрейм для всех ползунков
        sliders_frame = ttk.LabelFrame(main_frame, text="Color Models", padding=10)
        sliders_frame.pack(fill='both', expand=True, pady=10)

        # Создание ползунков для всех цветовых моделей в одном месте
        self.create_all_sliders(sliders_frame)

    def choose_from_palette(self):
        """Открывает диалог выбора цвета из палитры"""
        color_code = colorchooser.askcolor(
            title="Выберите цвет",
            initialcolor=self.get_current_hex_color()
        )

        if color_code[0] is not None:  # Если пользователь не нажал "Отмена"
            r, g, b = [int(x) for x in color_code[0]]
            self.set_color_from_rgb(r, g, b)

    def set_color_from_rgb(self, r, g, b):
        """Устанавливает цвет из RGB значений"""
        self.global_color.r = r
        self.global_color.g = g
        self.global_color.b = b
        self.update_all()

    def get_current_hex_color(self):
        """Возвращает текущий цвет в HEX формате"""
        return f"#{self.to_16(self.global_color.r)}{self.to_16(self.global_color.g)}{self.to_16(self.global_color.b)}"

    def create_all_sliders(self, parent):
        # RGB ползунки
        rgb_frame = ttk.LabelFrame(parent, text="RGB", padding=5)
        rgb_frame.pack(fill='x', pady=5)
        self.create_color_controls(rgb_frame, self.rgb, ["r", "g", "b"])

        # HSV ползунки
        hsv_frame = ttk.LabelFrame(parent, text="HSV", padding=5)
        hsv_frame.pack(fill='x', pady=5)
        self.create_color_controls(hsv_frame, self.hsv, ["h", "s", "v"])

        # CMYK ползунки
        cmyk_frame = ttk.LabelFrame(parent, text="CMYK", padding=5)
        cmyk_frame.pack(fill='x', pady=5)
        self.create_color_controls(cmyk_frame, self.cmyk, ["c", "m", "y", "k"])

    def create_color_controls(self, parent, color, field_order):
        for field in field_order:
            self.create_field_control(parent, color, field)

    def create_field_control(self, parent, color, field_name):
        frame = ttk.Frame(parent)
        frame.pack(fill='x', pady=2)

        slider_info = color.slider[field_name]

        # Метка с единицами измерения
        unit = ""
        if color.color_name == "hsv":
            if field_name in ["s", "v"]:
                unit = "%"
            elif field_name == "h":
                unit = "°"
        elif color.color_name == "cmyk":
            unit = "%"

        label_text = f'{field_name.upper()}:'
        if unit:
            label_text = f'{field_name.upper()} ({unit}):'

        label = ttk.Label(frame, text=label_text, width=8, font=('Arial', 9))
        label.pack(side='left')

        # Поле ввода
        var = tk.DoubleVar()
        entry_frame = ttk.Frame(frame)
        entry_frame.pack(side='left', padx=5)

        entry = ttk.Entry(entry_frame, textvariable=var, width=10, font=('Arial', 9))  # Увеличена ширина для тысячных
        entry.pack(side='left')

        # Добавляем значок процентов/градусов после поля ввода
        if unit:
            unit_label = ttk.Label(entry_frame, text=unit, font=('Arial', 9))
            unit_label.pack(side='left', padx=(2, 0))

        # Слайдер
        slider = ttk.Scale(
            frame,
            from_=slider_info[0],
            to=slider_info[1],
            orient='horizontal',
            variable=var,
            length=200
        )
        slider.pack(side='left', fill='x', expand=True, padx=5)

        # Метка с диапазоном значений
        range_label = ttk.Label(frame, text=f'[{slider_info[0]}-{slider_info[1]}]',
                                width=10, font=('Arial', 8))
        range_label.pack(side='right', padx=5)

        # Привязка событий
        def on_entry_change(*args):
            if self.updating:
                return

            try:
                value = float(var.get())
                # Проверка границ
                if value < slider_info[0]:
                    value = slider_info[0]
                    var.set(value)
                elif value > slider_info[1]:
                    value = slider_info[1]
                    var.set(value)

                # Округление в зависимости от типа значения
                if slider_info[2] >= 1:
                    value = round(value)  # Целое число
                else:
                    value = round(value, 3)  # Округление до тысячных
                var.set(value)

                setattr(color, field_name, value)
                self.global_color.from_rgb(color.to_rgb())
                self.update_all()

            except (ValueError, tk.TclError):
                pass

        def on_slider_change(event):
            if self.updating:
                return

            value = slider.get()
            if slider_info[2] >= 1:
                value = round(value)  # Целое число
            else:
                value = round(value, 3)  # Округление до тысячных
            var.set(value)
            setattr(color, field_name, value)
            self.global_color.from_rgb(color.to_rgb())
            self.update_all()

        var.trace('w', on_entry_change)
        slider.bind('<B1-Motion>', on_slider_change)
        slider.bind('<ButtonRelease-1>', on_slider_change)

        # Сохранение ссылок для обновления
        self.tied_fields.append({
            "object": color,
            "field_name": field_name,
            "var": var,
            "entry": entry,
            "slider": slider
        })

    def update_all(self):
        if self.updating:
            return

        self.updating = True

        # Обновление всех цветовых моделей из глобального цвета
        self.rgb.from_rgb(self.global_color)
        self.hsv.from_rgb(self.rgb)
        self.cmyk.from_rgb(self.rgb)

        # Обновление всех полей ввода с округлением
        for field_info in self.tied_fields:
            current_value = getattr(field_info["object"], field_info["field_name"])
            slider_info = field_info["object"].slider[field_info["field_name"]]

            # Округление в зависимости от типа значения
            if slider_info[2] >= 1:
                display_value = round(current_value)  # Целое число
            else:
                display_value = round(current_value, 3)  # Округление до тысячных

            field_info["var"].set(display_value)

        # Обновление hex значения
        hex_color = self.get_current_hex_color()
        self.selector_var.set(hex_color)

        # Обновление превью цвета
        self.color_preview.configure(
            bg=hex_color,
            text=hex_color
        )

        self.updating = False

    def to_16(self, value):
        hex_str = hex(int(value))[2:]
        return hex_str.zfill(2).upper()

    def on_selector_change(self, event):
        if self.updating:
            return

        try:
            color_str = self.selector_var.get().lstrip('#')
            if len(color_str) == 6:
                self.global_color.r = int(color_str[0:2], 16)
                self.global_color.g = int(color_str[2:4], 16)
                self.global_color.b = int(color_str[4:6], 16)
                self.update_all()
        except ValueError:
            pass


# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = ColorConverterApp(root)
    root.mainloop()