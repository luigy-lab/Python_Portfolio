from pathlib import Path
from tkinter import Tk, Button, Label, filedialog

from PIL import Image, ImageOps, ImageTk

WATERMARK = Path(__file__).with_name("watermark.png")
result = None


def upload():
    global result
    path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.webp")])
    if not path:
        return
    result = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    mark = ImageOps.contain(Image.open(WATERMARK).convert("RGB"), result.size)
    position = ((result.width - mark.width) // 2, (result.height - mark.height) // 2)
    # The watermark has a white background, so its inverted grayscale is the mask
    result.paste(mark, position, ImageOps.invert(mark.convert("L")))

    thumbnail = result.copy()
    thumbnail.thumbnail((600, 500))
    preview.image = ImageTk.PhotoImage(thumbnail)  # keep a reference or Tk drops it
    preview.config(image=preview.image)
    save_button.pack(pady=10)


def save():
    path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
    if path:
        result.save(path)


win = Tk()
win.title("Watermarker")
win.config(padx=20, pady=20)
Button(win, text="Upload Image", command=upload).pack()
preview = Label(win)
preview.pack()
save_button = Button(win, text="Save Watermarked Image", command=save)
win.mainloop()
