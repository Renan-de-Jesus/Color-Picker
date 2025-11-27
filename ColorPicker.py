import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw

def rgb_to_hsv(r, g, b):
    r, g, b = r/255, g/255, b/255
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    delta = max_c - min_c
    
    if delta == 0:
        h = 0
    elif max_c == r:
        h = 60 * (((g - b) / delta) % 6)
    elif max_c == g:
        h = 60 * (((b - r) / delta) + 2)
    else:
        h = 60 * (((r - g) / delta) + 4)
    
    s = 0 if max_c == 0 else delta / max_c
    v = max_c
    
    return round(h), round(s * 100), round(v * 100)

def hsv_to_rgb(h, s, v):
    s, v = s/100, v/100
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    
    if 0 <= h < 60:
        r, g, b = c, x, 0
    elif 60 <= h < 120:
        r, g, b = x, c, 0
    elif 120 <= h < 180:
        r, g, b = 0, c, x
    elif 180 <= h < 240:
        r, g, b = 0, x, c
    elif 240 <= h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    
    return round((r + m) * 255), round((g + m) * 255), round((b + m) * 255)

def rgb_to_cmyk(r, g, b):
    if r == 0 and g == 0 and b == 0:
        return 0, 0, 0, 100
    
    r, g, b = r/255, g/255, b/255
    k = 1 - max(r, g, b)
    c = (1 - r - k) / (1 - k)
    m = (1 - g - k) / (1 - k)
    y = (1 - b - k) / (1 - k)
    
    return round(c * 100), round(m * 100), round(y * 100), round(k * 100)

def cmyk_to_rgb(c, m, y, k):
    c, m, y, k = c/100, m/100, y/100, k/100
    r = 255 * (1 - c) * (1 - k)
    g = 255 * (1 - m) * (1 - k)
    b = 255 * (1 - y) * (1 - k)
    
    return round(r), round(g), round(b)

def rgb_to_gray(r, g, b):
    return round(0.299 * r + 0.587 * g + 0.114 * b)

class ColorPicker:
    def __init__(self, root):
        self.root = root
        self.root.title("Color Picker")
        self.root.geometry("550x700")
        self.root.resizable(False, False)
        
        self.current_hue = 0
        self.current_r = 255
        self.current_g = 0
        self.current_b = 0
        self.current_alpha = 255
        
        self.create_widgets()
        self.create_color_picker()
        self.update_color_display()
        
    def create_widgets(self):
        title = tk.Label(self.root, text="Color Picker", font=("Arial", 20, "bold"))
        title.pack(pady=15)
        
        self.color_display = tk.Canvas(self.root, width=400, height=80)
        self.color_display.pack(pady=10)
        self.create_checkerboard()
        
        picker_frame = tk.Frame(self.root)
        picker_frame.pack(pady=10)
        
        self.sv_canvas = tk.Canvas(picker_frame, width=300, height=300, cursor="crosshair")
        self.sv_canvas.pack(side=tk.LEFT, padx=5)
        self.sv_canvas.bind("<Button-1>", self.on_sv_click)
        self.sv_canvas.bind("<B1-Motion>", self.on_sv_click)
        
        self.hue_canvas = tk.Canvas(picker_frame, width=30, height=300, cursor="crosshair")
        self.hue_canvas.pack(side=tk.LEFT, padx=5)
        self.hue_canvas.bind("<Button-1>", self.on_hue_click)
        self.hue_canvas.bind("<B1-Motion>", self.on_hue_click)
        
        alpha_frame = tk.Frame(self.root)
        alpha_frame.pack(pady=10)
        
        tk.Label(alpha_frame, text="Alpha:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.alpha_slider = tk.Scale(alpha_frame, from_=0, to=255, orient=tk.HORIZONTAL, 
                                     length=300, command=self.update_alpha)
        self.alpha_slider.set(255)
        self.alpha_slider.pack(side=tk.LEFT, padx=5)
        self.alpha_value = tk.Label(alpha_frame, text="255", width=5, font=("Arial", 10))
        self.alpha_value.pack(side=tk.LEFT)
        
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=15)
        
        self.rgba_label = tk.Label(info_frame, text="RGBA: (255, 0, 0, 255)", 
                                    font=("Courier", 11), anchor="w", width=35)
        self.rgba_label.grid(row=0, column=0, sticky="w", pady=3)
        
        self.hex_label = tk.Label(info_frame, text="HEX: #FF0000", 
                                   font=("Courier", 11), anchor="w", width=35)
        self.hex_label.grid(row=1, column=0, sticky="w", pady=3)
        
        self.cmyk_label = tk.Label(info_frame, text="CMYK: (0, 100, 100, 0)", 
                                    font=("Courier", 11), anchor="w", width=35)
        self.cmyk_label.grid(row=2, column=0, sticky="w", pady=3)
        
        self.hsv_label = tk.Label(info_frame, text="HSV: (0, 100, 100)", 
                                   font=("Courier", 11), anchor="w", width=35)
        self.hsv_label.grid(row=3, column=0, sticky="w", pady=3)
        
        self.gray_label = tk.Label(info_frame, text="Grayscale: 76", 
                                    font=("Courier", 11), anchor="w", width=35)
        self.gray_label.grid(row=4, column=0, sticky="w", pady=3)
    
    def create_checkerboard(self):
        checker_size = 20
        for y in range(0, 80, checker_size):
            for x in range(0, 400, checker_size):
                color = "#CCCCCC" if (x // checker_size + y // checker_size) % 2 == 0 else "#FFFFFF"
                self.color_display.create_rectangle(x, y, x + checker_size, y + checker_size, 
                                                   fill=color, outline="")
        
    def create_color_picker(self):
        self.sv_image = Image.new("RGB", (300, 300))
        self.update_sv_picker()
        
        hue_image = Image.new("RGB", (30, 300))
        draw = ImageDraw.Draw(hue_image)
        for y in range(300):
            hue = int((y / 300) * 360)
            r, g, b = hsv_to_rgb(hue, 100, 100)
            draw.line([(0, y), (30, y)], fill=(r, g, b))
        
        self.hue_photo = ImageTk.PhotoImage(hue_image)
        self.hue_canvas.create_image(0, 0, anchor=tk.NW, image=self.hue_photo)
        
    def update_sv_picker(self):
        pixels = self.sv_image.load()
        base_r, base_g, base_b = hsv_to_rgb(self.current_hue, 100, 100)
        
        for y in range(300):
            for x in range(300):
                s = x / 300
                v = 1 - (y / 300)
                
                r = int(base_r * s * v + 255 * (1 - s) * v)
                g = int(base_g * s * v + 255 * (1 - s) * v)
                b = int(base_b * s * v + 255 * (1 - s) * v)
                
                pixels[x, y] = (r, g, b)
        
        self.sv_photo = ImageTk.PhotoImage(self.sv_image)
        self.sv_canvas.delete("all")
        self.sv_canvas.create_image(0, 0, anchor=tk.NW, image=self.sv_photo)
        
    def on_hue_click(self, event):
        y = max(0, min(299, event.y))
        self.current_hue = int((y / 300) * 360)
        self.update_sv_picker()
        
        h, s, v = rgb_to_hsv(self.current_r, self.current_g, self.current_b)
        self.current_r, self.current_g, self.current_b = hsv_to_rgb(self.current_hue, s, v)
        self.update_color_display()
        
    def on_sv_click(self, event):
        x = max(0, min(299, event.x))
        y = max(0, min(299, event.y))
        
        s = (x / 300) * 100
        v = (1 - y / 300) * 100
        
        self.current_r, self.current_g, self.current_b = hsv_to_rgb(self.current_hue, s, v)
        self.update_color_display()
        
    def update_alpha(self, _=None):
        self.current_alpha = self.alpha_slider.get()
        self.alpha_value.config(text=str(self.current_alpha))
        self.update_color_display()
        
    def update_color_display(self):
        r, g, b = self.current_r, self.current_g, self.current_b
        a = self.current_alpha
        
        self.color_display.delete("color_rect")
        
        color_image = Image.new("RGBA", (400, 80), (r, g, b, a))
        self.display_photo = ImageTk.PhotoImage(color_image)
        self.color_display.create_image(0, 0, anchor=tk.NW, image=self.display_photo, tags="color_rect")
        
        hex_color = f"#{r:02x}{g:02x}{b:02x}"
        
        self.rgba_label.config(text=f"RGBA: ({r}, {g}, {b}, {a})")
        self.hex_label.config(text=f"HEX: {hex_color.upper()}")
        
        c, m, y, k = rgb_to_cmyk(r, g, b)
        self.cmyk_label.config(text=f"CMYK: ({c}, {m}, {y}, {k})")
        
        h, s, v = rgb_to_hsv(r, g, b)
        self.hsv_label.config(text=f"HSV: ({h}°, {s}%, {v}%)")
        
        gray = rgb_to_gray(r, g, b)
        self.gray_label.config(text=f"Grayscale: {gray}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorPicker(root)
    root.mainloop()