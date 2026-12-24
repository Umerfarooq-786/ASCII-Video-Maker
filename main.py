import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "output"
CHARS = " .'`^,:;Il!i><~+_-?][}{1)(|\\/*tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

def load_font(size):
    candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            pass
    return ImageFont.load_default()

def convert_video(input_path, output_path, width=120, color_mode="Green", progress_callback=None):
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError("Could not open this video. Try an MP4, AVI, or MOV file.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0 or fps > 120:
        fps = 25
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    source_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    source_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if source_w <= 0 or source_h <= 0:
        cap.release()
        raise RuntimeError("Could not read the video's dimensions.")

    # Monospace glyphs are taller than wide; this correction preserves proportions.
    char_h = max(7, int((source_h / source_w) * width * 0.52))
    font_size = max(7, int(720 / width * 1.25))
    font = load_font(font_size)
    probe = Image.new("RGB", (100, 100))
    box = ImageDraw.Draw(probe).textbbox((0, 0), "M", font=font)
    cell_w, cell_h = max(1, box[2] - box[0]), max(1, box[3] - box[1] + 1)
    out_w, out_h = width * cell_w, char_h * cell_h

    OUTPUT_DIR.mkdir(exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (out_w, out_h))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create the output MP4 on this computer.")

    palette = {
        "Green": (80, 255, 120),
        "White": (245, 245, 245),
        "Amber": (255, 180, 55),
        "Blue": (90, 190, 255),
    }
    ink = palette.get(color_mode, palette["Green"])

    frame_no = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            tiny = cv2.resize(gray, (width, char_h), interpolation=cv2.INTER_AREA)
            canvas = Image.new("RGB", (out_w, out_h), (0, 0, 0))
            draw = ImageDraw.Draw(canvas)

            for y in range(char_h):
                for x in range(width):
                    brightness = int(tiny[y, x])
                    char_index = int(brightness / 255 * (len(CHARS) - 1))
                    ch = CHARS[char_index]
                    if ch != " ":
                        draw.text((x * cell_w, y * cell_h), ch, font=font, fill=ink)

            writer.write(cv2.cvtColor(np.asarray(canvas), cv2.COLOR_RGB2BGR))
            frame_no += 1
            if progress_callback and (frame_no % 3 == 0 or frame_no == total):
                progress_callback(min(100, int(frame_no / total * 100)))
    finally:
        cap.release()
        writer.release()

    if frame_no == 0:
        raise RuntimeError("No frames were read from this video.")
    return frame_no

class App:
    def __init__(self, root):
        self.root = root
        root.title("ASCII Video Maker")
        root.geometry("520x360")
        root.minsize(480, 340)
        self.video_path = tk.StringVar()
        self.width = tk.IntVar(value=120)
        self.color = tk.StringVar(value="Green")

        tk.Label(root, text="ASCII VIDEO MAKER", font=("Segoe UI", 19, "bold")).pack(pady=(18, 3))
        tk.Label(root, text="Turn your video into animated ASCII art", fg="#555").pack(pady=(0, 18))

        pick = tk.Frame(root)
        pick.pack(fill="x", padx=22)
        tk.Entry(pick, textvariable=self.video_path).pack(side="left", fill="x", expand=True, ipady=6)
        tk.Button(pick, text="Browse", command=self.browse).pack(side="left", padx=(8, 0))

        settings = tk.Frame(root)
        settings.pack(fill="x", padx=22, pady=18)
        tk.Label(settings, text="Detail (ASCII width):").grid(row=0, column=0, sticky="w")
        tk.Spinbox(settings, from_=60, to=200, increment=10, textvariable=self.width, width=8).grid(row=0, column=1, padx=8)
        tk.Label(settings, text="Text color:").grid(row=0, column=2, padx=(18, 5))
        ttk.Combobox(settings, textvariable=self.color, values=["Green", "White", "Amber", "Blue"], state="readonly", width=9).grid(row=0, column=3)

        self.progress = ttk.Progressbar(root, maximum=100)
        self.progress.pack(fill="x", padx=22, pady=(4, 8))
        self.status = tk.Label(root, text="Choose a video to get started.", fg="#555")
        self.status.pack()

        self.go = tk.Button(root, text="CONVERT TO ASCII VIDEO", command=self.convert,
                            bg="#168344", fg="white", font=("Segoe UI", 10, "bold"),
                            relief="flat", padx=18, pady=10)
        self.go.pack(pady=18)
        tk.Label(root, text="Your converted MP4 will be saved in the output folder.",
                 fg="#666", font=("Segoe UI", 8)).pack(side="bottom", pady=12)

    def browse(self):
        path = filedialog.askopenfilename(
            title="Choose a video",
            filetypes=[("Video files", "*.mp4 *.mov *.avi *.mkv *.m4v"), ("All files", "*.*")]
        )
        if path:
            self.video_path.set(path)

    def convert(self):
        path = self.video_path.get().strip()
        if not path or not Path(path).is_file():
            messagebox.showwarning("Choose a video", "Please browse and select a video file first.")
            return
        self.go.config(state="disabled")
        self.progress["value"] = 0
        self.status.config(text="Converting... larger videos may take a while.")
        self.root.update_idletasks()
        try:
            output = OUTPUT_DIR / f"{Path(path).stem}_ascii.mp4"
            count = convert_video(path, output, self.width.get(), self.color.get(),
                                  lambda value: self.set_progress(value))
            self.status.config(text=f"Done! {count:,} frames converted.")
            messagebox.showinfo("Conversion complete", f"Your ASCII video is ready:\n{output}")
        except Exception as exc:
            self.status.config(text="Conversion failed.")
            messagebox.showerror("Conversion error", str(exc))
        finally:
            self.go.config(state="normal")

    def set_progress(self, value):
        self.progress["value"] = value
        self.root.update_idletasks()

if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
