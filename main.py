import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk


class MorphologicalOperations:
    def __init__(self, root):
        self.root = root
        self.root.title("Morphological Operations")
        self.root.geometry("1100x700")

        self.original_image = None
        self.current_image = None
        self.image_path = ""
        self.structuring_element = np.ones((3, 3), dtype=np.uint8)  # Domyślny element 3x3
        self.image_label = None

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_frame = ttk.Frame(main_frame, width=350)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_frame.pack_propagate(False)

        self.setup_image_display(left_frame)
        self.setup_controls(right_frame)

    def setup_image_display(self, parent):
        self.canvas = tk.Canvas(parent, bg='white', relief=tk.SUNKEN, bd=2)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.image_label = ttk.Label(self.canvas, text="No image loaded")
        self.image_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def setup_controls(self, parent):
        ttk.Label(parent, text="Morphological Operations", font=('Arial', 12, 'bold')).pack(pady=5)

        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(button_frame, text="Load Image", command=self.load_image).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Reset Image", command=self.reset_image).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Save Image", command=self.save_image).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Define Structuring Element",
                   command=self.define_structuring_element).pack(fill=tk.X, pady=2)

        separator = ttk.Separator(parent, orient='horizontal')
        separator.pack(fill=tk.X, pady=10)

        ttk.Label(parent, text="Basic Operations:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=5)

        operations = [
            ("Dilation", self.apply_dilation),
            ("Erosion", self.apply_erosion),
            ("Opening", self.apply_opening),
            ("Closing", self.apply_closing)
        ]

        for text, command in operations:
            ttk.Button(parent, text=text, command=command).pack(fill=tk.X, pady=2)

        separator2 = ttk.Separator(parent, orient='horizontal')
        separator2.pack(fill=tk.X, pady=10)

        ttk.Label(parent, text="Hit-or-Miss Operations:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=5)

        hitmiss_operations = [
            ("Hit-or-Miss", self.apply_hit_or_miss),
            ("Thinning", self.apply_thinning),
            ("Thickening", self.apply_thickening)
        ]

        for text, command in hitmiss_operations:
            ttk.Button(parent, text=text, command=command).pack(fill=tk.X, pady=2)

        separator3 = ttk.Separator(parent, orient='horizontal')
        separator3.pack(fill=tk.X, pady=10)

        self.current_se_label = ttk.Label(parent, text="Current SE: 3x3 all ones", wraplength=300)
        self.current_se_label.pack(pady=5)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif")]
        )

        if file_path:
            try:
                self.image_path = file_path
                img = Image.open(file_path)
                self.original_image = np.array(img)

                # Zachowujemy oryginalny obraz bez konwersji
                self.current_image = self.original_image.copy()

                # Usuń napis "No image loaded"
                if self.image_label:
                    self.image_label.destroy()
                    self.image_label = None

                self.display_image()
                messagebox.showinfo("Info",
                                    "Image loaded. It will be automatically converted to binary when applying operations.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")

    def convert_to_binary(self, img):
        if len(img.shape) == 3:
            gray = 0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]
            binary = (gray > 128).astype(np.uint8) * 255
        else:
            binary = (img > 128).astype(np.uint8) * 255
        return binary

    def save_image(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image to save")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
        )

        if file_path:
            try:
                Image.fromarray(self.current_image).save(file_path)
                messagebox.showinfo("Success", "Image saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")

    def reset_image(self):
        if self.original_image is not None:
            self.current_image = self.original_image.copy()
            self.display_image()

    def display_image(self):
        if self.current_image is None:
            return

        pil_image = Image.fromarray(self.current_image)

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width > 1 and canvas_height > 1:
            ratio = min(canvas_width / pil_image.width, canvas_height / pil_image.height) * 0.95
            new_width = int(pil_image.width * ratio)
            new_height = int(pil_image.height * ratio)

            pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        self.tk_image = ImageTk.PhotoImage(pil_image)
        self.canvas.delete("all")
        self.canvas.create_image(canvas_width // 2, canvas_height // 2, image=self.tk_image, anchor=tk.CENTER)

    def define_structuring_element(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Define Structuring Element")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Enter rows and columns (e.g., 3 3):").pack(pady=5)

        size_frame = ttk.Frame(dialog)
        size_frame.pack(pady=5)

        ttk.Label(size_frame, text="Rows:").pack(side=tk.LEFT, padx=5)
        rows_var = tk.StringVar(value="3")
        rows_entry = ttk.Entry(size_frame, textvariable=rows_var, width=10)
        rows_entry.pack(side=tk.LEFT, padx=5)

        ttk.Label(size_frame, text="Columns:").pack(side=tk.LEFT, padx=5)
        cols_var = tk.StringVar(value="3")
        cols_entry = ttk.Entry(size_frame, textvariable=cols_var, width=10)
        cols_entry.pack(side=tk.LEFT, padx=5)

        def create_matrix_entries():
            for widget in matrix_frame.winfo_children():
                widget.destroy()

            try:
                rows = int(rows_var.get())
                cols = int(cols_var.get())

                if rows <= 0 or cols <= 0:
                    messagebox.showerror("Error", "Rows and columns must be positive")
                    return

                self.matrix_vars = []
                for i in range(rows):
                    row_vars = []
                    row_frame = ttk.Frame(matrix_frame)
                    row_frame.pack()
                    for j in range(cols):
                        var = tk.StringVar(value="1")
                        entry = ttk.Entry(row_frame, textvariable=var, width=3)
                        entry.pack(side=tk.LEFT, padx=2, pady=2)
                        row_vars.append(var)
                    self.matrix_vars.append(row_vars)

            except ValueError:
                messagebox.showerror("Error", "Invalid input")

        ttk.Button(dialog, text="Create Matrix", command=create_matrix_entries).pack(pady=5)

        matrix_frame = ttk.Frame(dialog)
        matrix_frame.pack(pady=10)

        create_matrix_entries()

        def apply_se():
            try:
                rows = int(rows_var.get())
                cols = int(cols_var.get())

                se = np.zeros((rows, cols), dtype=np.uint8)
                for i in range(rows):
                    for j in range(cols):
                        value = int(self.matrix_vars[i][j].get())
                        se[i, j] = 1 if value != 0 else 0

                self.structuring_element = se
                non_zero_count = np.sum(se)
                self.current_se_label.config(
                    text=f"Current SE: {rows}x{cols}, {non_zero_count} ones"
                )
                dialog.destroy()
                messagebox.showinfo("Success", "Structuring element defined successfully")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to create SE: {str(e)}")

        def cancel():
            dialog.destroy()

        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Apply", command=apply_se).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="Cancel", command=cancel).pack(side=tk.RIGHT, padx=20)

    def apply_operation(self, operation_func):
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return

        if self.structuring_element is None:
            messagebox.showwarning("Warning", "Please define structuring element first")
            return

        try:
            # Konwertuj do binarnego przed operacją
            binary_image = self.convert_to_binary(self.current_image)
            result = operation_func(binary_image, self.structuring_element)
            self.current_image = result
            self.display_image()
        except Exception as e:
            messagebox.showerror("Error", f"Operation failed: {str(e)}")

    # Nowe metody wrapper do wywoływania z GUI
    def apply_dilation(self):
        self.apply_operation(self.dilation)

    def apply_erosion(self):
        self.apply_operation(self.erosion)

    def apply_opening(self):
        self.apply_operation(self.opening)

    def apply_closing(self):
        self.apply_operation(self.closing)

    def apply_hit_or_miss(self):
        self.apply_operation(self.hit_or_miss)

    def apply_thinning(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return

        try:
            binary_image = self.convert_to_binary(self.current_image)
            result = self.thinning(binary_image, self.structuring_element)
            self.current_image = result
            self.display_image()
        except Exception as e:
            messagebox.showerror("Error", f"Operation failed: {str(e)}")

    def apply_thickening(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return

        try:
            binary_image = self.convert_to_binary(self.current_image)
            result = self.thickening(binary_image, self.structuring_element)
            self.current_image = result
            self.display_image()
        except Exception as e:
            messagebox.showerror("Error", f"Operation failed: {str(e)}")

    # Oryginalne metody operacji morfologicznych
    def dilation(self, img, se):
        height, width = img.shape
        se_height, se_width = se.shape
        pad_h = se_height // 2
        pad_w = se_width // 2

        padded_img = np.zeros((height + 2 * pad_h, width + 2 * pad_w), dtype=np.uint8)
        padded_img[pad_h:pad_h + height, pad_w:pad_w + width] = img

        result = np.zeros_like(img)

        for i in range(height):
            for j in range(width):
                region = padded_img[i:i + se_height, j:j + se_width]

                max_val = 0
                for m in range(se_height):
                    for n in range(se_width):
                        if se[m, n] == 1:
                            max_val = max(max_val, region[m, n])

                result[i, j] = max_val

        return result

    def erosion(self, img, se):
        height, width = img.shape
        se_height, se_width = se.shape
        pad_h = se_height // 2
        pad_w = se_width // 2

        padded_img = np.zeros((height + 2 * pad_h, width + 2 * pad_w), dtype=np.uint8)
        padded_img[pad_h:pad_h + height, pad_w:pad_w + width] = img

        result = np.zeros_like(img)

        for i in range(height):
            for j in range(width):
                region = padded_img[i:i + se_height, j:j + se_width]

                min_val = 255
                for m in range(se_height):
                    for n in range(se_width):
                        if se[m, n] == 1:
                            min_val = min(min_val, region[m, n])

                result[i, j] = min_val

        return result

    def opening(self, img, se):
        eroded = self.erosion(img, se)
        dilated = self.dilation(eroded, se)
        return dilated

    def closing(self, img, se):
        dilated = self.dilation(img, se)
        eroded = self.erosion(dilated, se)
        return eroded

    def hit_or_miss(self, img, se):
        height, width = img.shape
        se_height, se_width = se.shape
        pad_h = se_height // 2
        pad_w = se_width // 2

        padded_img = np.zeros((height + 2 * pad_h, width + 2 * pad_w), dtype=np.uint8)
        padded_img[pad_h:pad_h + height, pad_w:pad_w + width] = img

        result = np.zeros_like(img)

        for i in range(height):
            for j in range(width):
                region = padded_img[i:i + se_height, j:j + se_width]

                hit = True
                for m in range(se_height):
                    for n in range(se_width):
                        if se[m, n] == 1 and region[m, n] != 255:
                            hit = False
                            break
                        if se[m, n] == 0 and region[m, n] == 255:
                            hit = False
                            break
                    if not hit:
                        break

                result[i, j] = 255 if hit else 0

        return result

    def thinning(self, img, se=None):
        if se is None:
            se = np.array([[0, 0, 0],
                           [1, 1, 1],
                           [0, 0, 0]], dtype=np.uint8)

        height, width = img.shape
        result = img.copy()
        changed = True

        while changed:
            changed = False
            hitmiss_result = self.hit_or_miss(result, se)

            for i in range(height):
                for j in range(width):
                    if hitmiss_result[i, j] == 255:
                        result[i, j] = 0
                        changed = True

        return result

    def thickening(self, img, se=None):
        if se is None:
            se = np.array([[0, 0, 0],
                           [1, 1, 1],
                           [0, 0, 0]], dtype=np.uint8)

        height, width = img.shape
        result = img.copy()
        changed = True

        while changed:
            changed = False
            hitmiss_result = self.hit_or_miss(result, se)

            for i in range(height):
                for j in range(width):
                    if hitmiss_result[i, j] == 255:
                        result[i, j] = 255
                        changed = True

        return result


if __name__ == "__main__":
    root = tk.Tk()
    app = MorphologicalOperations(root)
    root.mainloop()