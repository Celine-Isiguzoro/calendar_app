import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import calendar
from datetime import datetime, date
from PIL import Image, ImageDraw, ImageFont, ImageTk
import os

# ================================
# Igbo Market Days
# ================================
MARKET_DAYS = ["Eke", "Orie", "Afọ", "Nkwọ"]
MARKET_COLORS = {
    "Eke": "#1E90FF",
    "Orie": "#FF8C00",
    "Afọ": "#228B22",
    "Nkwọ": "#B22222"
}
START_DATE = date(2024, 1, 1)  # Arbitrary start as Eke

# ================================
# Helper Functions
# ================================
def get_market_day(target_date: date):
    delta = (target_date - START_DATE).days
    return MARKET_DAYS[delta % 4]

def draw_calendar_png(year, month, bg_color, text_color, filename, bg_image=None):
    try:
        WIDTH, HEIGHT = 900, 750
        img = Image.new("RGB", (WIDTH, HEIGHT), bg_color)
        draw = ImageDraw.Draw(img)

        # If user supplied a background image
        if bg_image:
            try:
                bg_img = Image.open(bg_image).resize((WIDTH, HEIGHT))
                img.paste(bg_img)
            except:
                pass

        # Fonts
        try:
            title_font = ImageFont.truetype("arial.ttf", 48)
            day_font = ImageFont.truetype("arial.ttf", 28)
            market_font = ImageFont.truetype("arial.ttf", 22)
        except:
            title_font = ImageFont.load_default()
            day_font = ImageFont.load_default()
            market_font = ImageFont.load_default()

        # Title
        month_name = calendar.month_name[month]
        draw.text((WIDTH//2, 20), f"{month_name} {year}", fill=text_color, font=title_font, anchor="ms")

        # Days header
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        x_start = 80
        for i, d in enumerate(days):
            draw.text((x_start + i * 110, 120), d, fill=text_color, font=day_font)

        # Dates + Market Days
        cal = calendar.monthcalendar(year, month)
        start_market_index = MARKET_DAYS.index(get_market_day(date(year, month, 1)))

        y = 170
        index = start_market_index
        for week in cal:
            x = 80
            for day in week:
                if day != 0:
                    draw.text((x, y), str(day), fill=text_color, font=day_font)
                    mday = MARKET_DAYS[index % 4]
                    draw.text((x, y+35), mday, fill=MARKET_COLORS[mday], font=market_font)
                    index += 1
                x += 110
            y += 100

        img.save(filename)
        return True
    except Exception as e:
        print("Error generating PNG:", e)
        return False

# ================================
# GUI Class
# ================================
class CalendarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Calendar App by Team_6 Avengers")
        self.root.geometry("600x450")
        self.root.configure(bg="#D9EAF7")  # Soft blue background

        # ===== CUSTOM ICON =====
        try:
            icon_img = tk.PhotoImage(file="avengers.jpeg")  # <-- Replace with your own icon file path
            self.root.iconphoto(False, icon_img)
        except:
            pass

        # Variables
        self.lang_var = tk.StringVar()
        self.year_var = tk.StringVar()
        self.month_var = tk.StringVar()
        self.bg_color = "#F2E3C6"
        self.text_color = "#000000"
        self.bg_image_path = None
        self.output_dir = tk.StringVar()

        # Header
        header = tk.Label(root, text="Calendar Generator App", font=("Arial", 16, "bold"), bg="#D9EAF7")
        header.pack(pady=10)

        # Form frame
        self.form_frame = tk.Frame(root, bg="#D9EAF7")
        self.form_frame.pack(pady=10)

        # Language dropdown
        tk.Label(self.form_frame, text="Language:", bg="#D9EAF7").grid(row=0, column=0, sticky="w")
        lang_menu = ttk.Combobox(self.form_frame, textvariable=self.lang_var,
                                 values=["English", "French", "Spanish", "German"], state="readonly")
        lang_menu.grid(row=0, column=1, pady=5)

        # Year dropdown
        tk.Label(self.form_frame, text="Year:", bg="#D9EAF7").grid(row=1, column=0, sticky="w")
        year_menu = ttk.Combobox(self.form_frame, textvariable=self.year_var,
                                 values=[str(y) for y in range(1900, 2101)], state="readonly")
        year_menu.grid(row=1, column=1, pady=5)

        # Month dropdown
        tk.Label(self.form_frame, text="Month:", bg="#D9EAF7").grid(row=2, column=0, sticky="w")
        month_menu = ttk.Combobox(self.form_frame, textvariable=self.month_var,
                                  values=list(calendar.month_name[1:]), state="readonly")
        month_menu.grid(row=2, column=1, pady=5)

        # Output folder
        tk.Label(self.form_frame, text="Select Folder:", bg="#D9EAF7").grid(row=3, column=0, sticky="w")
        dir_frame = tk.Frame(self.form_frame, bg="#D9EAF7")
        dir_frame.grid(row=3, column=1, sticky="ew")
        self.dir_entry = tk.Entry(dir_frame, textvariable=self.output_dir, state="readonly")
        self.dir_entry.pack(side="left", fill="x", expand=True)
        tk.Button(dir_frame, text="Browse", command=self.select_folder).pack(side="right", padx=5)

        # Color buttons
        self.bg_button = tk.Button(self.form_frame, text="Choose Background Color", command=self.choose_bg_color, width=25)
        self.bg_button.grid(row=4, column=0, pady=10)
        self.text_button = tk.Button(self.form_frame, text="Choose Text Color", command=self.choose_text_color, width=25)
        self.text_button.grid(row=4, column=1, pady=10)

        # Background Image button
        self.bg_img_button = tk.Button(self.form_frame, text="Choose Background Image (Optional)", command=self.choose_bg_image, width=50)
        self.bg_img_button.grid(row=5, column=0, columnspan=2, pady=10)

        # Action buttons
        self.preview_btn = tk.Button(root, text="Preview Calendar", command=self.preview_calendar, width=25, state="disabled")
        self.preview_btn.pack(pady=5)
        self.save_btn = tk.Button(root, text="Print Calendar (PNG)", command=self.save_calendar, width=25, state="disabled")
        self.save_btn.pack(pady=5)

        # Monitor fields
        self.root.after(500, self.monitor_fields)

    # ----------------------------
    # Color/image/folder pickers
    # ----------------------------
    def choose_bg_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.bg_color = color

    def choose_text_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.text_color = color

    def choose_bg_image(self):
        path = filedialog.askopenfilename(title="Select Background Image",
                                          filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            self.bg_image_path = path

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir.set(folder)

    # ----------------------------
    # Field monitor
    # ----------------------------
    def monitor_fields(self):
        if self.year_var.get() and self.month_var.get() and self.output_dir.get():
            self.preview_btn.config(state="normal")
            self.save_btn.config(state="normal")
        else:
            self.preview_btn.config(state="disabled")
            self.save_btn.config(state="disabled")
        self.root.after(500, self.monitor_fields)

    # ----------------------------
    # Preview
    # ----------------------------
    def preview_calendar(self):
        year = int(self.year_var.get())
        month = list(calendar.month_name).index(self.month_var.get())
        filename = "preview_calendar.png"
        draw_calendar_png(year, month, self.bg_color, self.text_color, filename, self.bg_image_path)
        Image.open(filename).show()

    # ----------------------------
    # Save PNG
    # ----------------------------
    def save_calendar(self):
        year = int(self.year_var.get())
        month = list(calendar.month_name).index(self.month_var.get())
        folder = self.output_dir.get()
        filename = os.path.join(folder, f"{self.month_var.get()}_{year}.png")
        success = draw_calendar_png(year, month, self.bg_color, self.text_color, filename, self.bg_image_path)
        if success:
            messagebox.showinfo("Success", f"Calendar saved at {filename}")
        else:
            messagebox.showerror("Error", "Failed to generate calendar PNG.")

# ================================
# Run App
# ================================
if __name__ == "__main__":
    root = tk.Tk()
    app = CalendarApp(root)
    root.mainloop()
