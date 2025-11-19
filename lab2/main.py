import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib

matplotlib.use('TkAgg')
import os


class ImageProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Обработка изображений - Поэлементные операции и гистограммы")
        self.root.geometry("1280x800")

        self.original_image = None
        self.processed_image = None

        # Получаем путь к папке проекта
        self.project_folder = os.getcwd()

        self.setup_ui()

    def setup_ui(self):
        """Создание интерфейса"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая панель - управление
        left_frame = ttk.Frame(main_frame, width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        left_frame.pack_propagate(False)  # Фиксируем ширину

        # Правая панель - изображения и гистограммы
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Загрузка изображений
        load_frame = ttk.LabelFrame(left_frame, text="Загрузка изображений", padding=10)
        load_frame.pack(fill=tk.X, pady=5)

        ttk.Button(load_frame, text="Загрузить изображение",
                   command=self.load_image).pack(fill=tk.X)

        # Параметры линейного контрастирования
        contrast_frame = ttk.LabelFrame(left_frame, text="Линейное контрастирование", padding=10)
        contrast_frame.pack(fill=tk.X, pady=5)



        ttk.Button(contrast_frame, text="Применить линейное контрастирование",
                   command=self.apply_linear_contrast).pack(fill=tk.X, pady=5)



        # Поэлементные преобразования
        elemnt_frame = ttk.LabelFrame(left_frame, text="поэлементные операции", padding=10)
        elemnt_frame.pack(fill=tk.X, pady=5)

        ttk.Button(elemnt_frame, text="Логарифмическое (log)",
                   command=self.apply_log_transform).pack(fill=tk.X, pady=2)

        ttk.Button(elemnt_frame, text="Квадратичное (x²)",
                   command=self.apply_square_transform).pack(fill=tk.X, pady=2)

        ttk.Button(elemnt_frame, text="Экспоненциальное (exp)",
                   command=self.apply_exp_transform).pack(fill=tk.X, pady=2)

        # Альфа параметр
        alpha_frame = ttk.Frame(elemnt_frame)
        alpha_frame.pack(fill=tk.X, pady=2)

        ttk.Label(alpha_frame, text="контраст:").pack(side=tk.LEFT)
        self.alpha_value_label = ttk.Label(alpha_frame, text="1.00", width=6)
        self.alpha_value_label.pack(side=tk.RIGHT)

        self.alpha_var = tk.DoubleVar(value=1.0)
        alpha_scale = ttk.Scale(elemnt_frame, from_=0.01, to=10.0,
                                variable=self.alpha_var, orient=tk.HORIZONTAL,
                                command=self.update_alpha_value)
        alpha_scale.pack(fill=tk.X, pady=2)

        # Бета параметр
        beta_frame = ttk.Frame(elemnt_frame)
        beta_frame.pack(fill=tk.X, pady=2)

        ttk.Label(beta_frame, text="яркость:").pack(side=tk.LEFT)
        self.beta_value_label = ttk.Label(beta_frame, text="0", width=6)
        self.beta_value_label.pack(side=tk.RIGHT)

        self.beta_var = tk.IntVar(value=0)
        beta_scale = ttk.Scale(elemnt_frame, from_=-255, to=255,
                               variable=self.beta_var, orient=tk.HORIZONTAL,
                               command=self.update_beta_value)
        beta_scale.pack(fill=tk.X, pady=2)

        ttk.Button(elemnt_frame, text="Применить Яркость и контраст",
                   command=self.apply_element_operations).pack(fill=tk.X, pady=5)

        # Гистограммы
        hist_frame = ttk.LabelFrame(left_frame, text="Гистограммы", padding=10)
        hist_frame.pack(fill=tk.X, pady=0)

        ttk.Button(hist_frame, text="Эквализация гистограммы (RGB)",
                   command=self.apply_histogram_equalization_rgb).pack(fill=tk.X, pady=2)

        ttk.Button(hist_frame, text="Эквализация гистограммы (HSV)",
                   command=self.apply_histogram_equalization_hsv).pack(fill=tk.X, pady=2)

        # Кнопка сохранения
        save_frame = ttk.LabelFrame(left_frame, text="Сохранение", padding=10)
        save_frame.pack(fill=tk.X, pady=5)

        ttk.Button(save_frame, text="Сохранить обработанное изображение",
                   command=self.save_image).pack(fill=tk.X, pady=2)

        # Область для изображений
        image_frame = ttk.LabelFrame(right_frame, text="Изображения", padding=10)
        image_frame.pack(fill=tk.BOTH, expand=True)

        # Фрейм для изображений (без прокрутки)
        self.image_container = ttk.Frame(image_frame)
        self.image_container.pack(fill=tk.BOTH, expand=True)

        # Метки для изображений
        self.original_label = ttk.Label(self.image_container, text="Оригинальное изображение",
                                        font=('Arial', 10, 'bold'))
        self.original_label.grid(row=0, column=0, padx=10, pady=0, sticky='w')

        self.processed_label = ttk.Label(self.image_container, text="Обработанное изображение",
                                         font=('Arial', 10, 'bold'))
        self.processed_label.grid(row=0, column=1, padx=10, pady=0, sticky='w')

        self.original_image_label = ttk.Label(self.image_container)
        self.original_image_label.grid(row=1, column=0, padx=10, pady=5)

        self.processed_image_label = ttk.Label(self.image_container)
        self.processed_image_label.grid(row=1, column=1, padx=10, pady=5)

        # Область для гистограмм
        hist_frame_main = ttk.LabelFrame(right_frame, text="Гистограммы", padding=10)
        hist_frame_main.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # Фрейм для гистограмм
        self.hist_container = ttk.Frame(hist_frame_main)
        self.hist_container.pack(fill=tk.BOTH, expand=True)

        # Инициализация гистограмм
        self.hist_fig = None
        self.hist_canvas_widget = None

    def update_alpha_value(self, event=None):
        """Обновление значения альфа"""
        alpha_value = self.alpha_var.get()
        self.alpha_value_label.config(text=f"{alpha_value:.2f}")

    def update_beta_value(self, event=None):
        """Обновление значения бета"""
        beta_value = self.beta_var.get()
        self.beta_value_label.config(text=f"{beta_value}")

    def load_image(self):
        """Загрузка изображения с диска"""
        file_path = filedialog.askopenfilename(
            initialdir=self.project_folder,
            title="Выберите изображение",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"), ("All files", "*.*")]
        )
        if file_path:
            try:
                self.original_image = cv2.imread(file_path)
                if self.original_image is not None:
                    self.processed_image = self.original_image.copy()
                    self.display_images()
                    # Автоматически показываем гистограммы при загрузке
                    self.show_histograms()
                else:
                    messagebox.showerror("Ошибка", "Не удалось загрузить изображение")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при загрузке: {str(e)}")

    def apply_element_operations(self):
        alpha = self.alpha_var.get()
        beta = self.beta_var.get()

        self.processed_image = cv2.convertScaleAbs(self.original_image, alpha=alpha, beta=beta)
        self.display_images()
        # Обновляем гистограммы после применения контрастирования
        self.show_histograms()

    def apply_linear_contrast(self):
        """Применение линейного контрастирования"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        if len(self.original_image.shape) == 3:
            contrasted_color = self.original_image.copy().astype(np.float32)
            for i in range(3):
                channel = self.original_image[:, :, i]
                min_channel = np.min(channel)
                max_channel = np.max(channel)
                if max_channel > min_channel:
                    contrasted_color[:, :, i] = ((channel - min_channel) * (255.0 / (max_channel - min_channel)))

            contrasted_color = contrasted_color.astype(np.uint8)
            self.processed_image = contrasted_color

        self.display_images()
        # Обновляем гистограммы после применения контрастирования
        self.show_histograms()

    def apply_log_transform(self):
        """Логарифмическое преобразование"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        # Конвертируем в float для вычислений
        img_float = self.original_image.astype(np.float32)

        # Применяем логарифмическое преобразование: c * log(1 + x)
        c = 255 / np.log(1 + np.max(img_float))
        log_transformed = c * np.log(1 + img_float)

        # Конвертируем обратно в uint8
        self.processed_image = np.uint8(log_transformed)
        self.display_images()
        self.show_histograms()

    def apply_square_transform(self):
        """Квадратичное преобразование"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        # Конвертируем в float для вычислений
        img_float = self.original_image.astype(np.float32)

        # Нормализуем и применяем квадратичное преобразование
        img_normalized = img_float / 255.0
        squared = img_normalized ** 2

        # Масштабируем обратно к диапазону 0-255
        self.processed_image = np.uint8(squared * 255)
        self.display_images()
        self.show_histograms()

    def apply_exp_transform(self):
        """Экспоненциальное преобразование"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        # Конвертируем в float для вычислений
        img_float = self.original_image.astype(np.float32)

        # Нормализуем и применяем экспоненциальное преобразование
        img_normalized = img_float / 255.0
        exp_transformed = np.exp(img_normalized)

        # Нормализуем результат к диапазону 0-255
        exp_normalized = exp_transformed / np.max(exp_transformed)
        self.processed_image = np.uint8(exp_normalized * 255)
        self.display_images()
        self.show_histograms()

    def apply_histogram_equalization_rgb(self):
        """Эквализация гистограммы в RGB пространстве"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        # Эквализация для каждого канала отдельно
        channels = cv2.split(self.original_image)
        eq_channels = []

        for channel in channels:
            eq_channels.append(cv2.equalizeHist(channel))

        self.processed_image = cv2.merge(eq_channels)
        self.display_images()
        # Обновляем гистограммы после эквализации
        self.show_histograms()

    def apply_histogram_equalization_hsv(self):
        """Эквализация гистограммы в HSV пространстве (только яркость)"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        # Конвертация в HSV
        hsv = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2HSV)

        # Эквализация только канала Value (яркость)
        hsv[:, :, 2] = cv2.equalizeHist(hsv[:, :, 2])

        # Обратная конвертация в BGR
        self.processed_image = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        self.display_images()
        # Обновляем гистограммы после эквализации
        self.show_histograms()

    def show_histograms(self):
        """Построение гистограмм в основном окне"""
        if self.original_image is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите изображение")
            return

        # Очищаем предыдущие гистограммы
        for widget in self.hist_container.winfo_children():
            widget.destroy()

        # Создаем график с уменьшенным размером
        self.hist_fig, ((ax1, ax2)) = plt.subplots(1, 2, figsize=(10, 5))

        # Гистограмма оригинального изображения
        colors = ('b', 'g', 'r')
        color_names = ('Синий', 'Зеленый', 'Красный')
        for i, (color, name) in enumerate(zip(colors, color_names)):
            hist = cv2.calcHist([self.original_image], [i], None, [256], [0, 256])
            ax1.plot(hist, color=color, label=name, alpha=0.8, linewidth=1)
        ax1.set_title('Оригинальное изображение', fontsize=10)
        ax1.set_xlim([0, 256])
        ax1.legend(fontsize=8)
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(labelsize=8)

        # Гистограмма обработанного изображения
        for i, (color, name) in enumerate(zip(colors, color_names)):
            hist = cv2.calcHist([self.processed_image], [i], None, [256], [0, 256])
            ax2.plot(hist, color=color, label=name, alpha=0.8, linewidth=1)
        ax2.set_title('Обработанное изображение', fontsize=10)
        ax2.set_xlim([0, 256])
        ax2.legend(fontsize=8)
        ax2.grid(True, alpha=0.3)
        ax2.tick_params(labelsize=8)

        plt.tight_layout()

        # Встраиваем график в Tkinter
        self.hist_canvas_widget = FigureCanvasTkAgg(self.hist_fig, self.hist_container)
        self.hist_canvas_widget.draw()
        self.hist_canvas_widget.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def display_images(self):
        """Отображение изображений в интерфейсе"""
        if self.original_image is not None:
            # Масштабируем изображения для отображения (уменьшаем размер для 1280x1024)
            display_orig = self.resize_image(self.original_image, 410)
            display_proc = self.resize_image(self.processed_image, 410)

            # Конвертируем для Tkinter
            tk_orig = self.cv2_to_tkinter(display_orig)
            tk_proc = self.cv2_to_tkinter(display_proc)

            # Обновляем метки
            self.original_image_label.configure(image=tk_orig)
            self.original_image_label.image = tk_orig

            self.processed_image_label.configure(image=tk_proc)
            self.processed_image_label.image = tk_proc

    def resize_image(self, image, max_size):
        """Масштабирование изображения"""
        h, w = image.shape[:2]
        if h > w:
            new_h = max_size
            new_w = int(w * max_size / h)
        else:
            new_w = max_size
            new_h = int(h * max_size / w)

        return cv2.resize(image, (new_w, new_h))

    def cv2_to_tkinter(self, image):
        """Конвертация изображения OpenCV в формат Tkinter"""
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(image_rgb)
        return ImageTk.PhotoImage(pil_image)

    def save_image(self):
        """Сохранение обработанного изображения"""
        if self.processed_image is None:
            messagebox.showwarning("Предупреждение", "Нет обработанного изображения для сохранения")
            return

        file_path = filedialog.asksaveasfilename(
            initialdir=self.project_folder,
            title="Сохранить изображение",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
        )
        if file_path:
            try:
                cv2.imwrite(file_path, self.processed_image)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")


def main():
    root = tk.Tk()
    app = ImageProcessorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()