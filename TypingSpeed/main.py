import tkinter as tk

TEST_SECONDS = 60
FONT = ("Consolas", 16)
SCORE_FILE = "highscore.txt"

SAMPLES = [
    "The quick brown fox jumps over the lazy dog while the morning sun climbs "
    "slowly above the hills. A gentle wind moves through the tall grass, and "
    "somewhere far away a church bell begins to ring.",
    "Learning to program is a lot like learning a new language. At first every "
    "word feels strange, but with daily practice the patterns become familiar "
    "and you start to think in them without even trying.",
    "A good cup of coffee can turn a slow morning into a productive one. Grind "
    "the beans fresh, heat the water just below boiling, and give yourself a few "
    "quiet minutes before the day begins.",
    "The ocean covers more than two thirds of our planet, yet much of it remains "
    "unexplored. Deep below the waves live creatures that make their own light "
    "and survive under enormous pressure.",
    "Small habits repeated every day lead to remarkable results over time. Read "
    "ten pages, walk for twenty minutes, or practice an instrument, and after a "
    "year you will hardly recognise your own progress.",
]

sample_number = -1
text_to_type = ""
typed = []  # True or False for each character typed
time_left = TEST_SECONDS
timer = None


def read_high_score():
    try:
        with open(SCORE_FILE) as file:
            return int(file.read())
    except (FileNotFoundError, ValueError):
        return 0


def restart():
    global sample_number, text_to_type, typed, time_left, timer
    if timer:
        window.after_cancel(timer)
        timer = None
    typed = []
    time_left = TEST_SECONDS

    # Start from the next sample, followed by the others so text never runs out.
    sample_number = (sample_number + 1) % len(SAMPLES)
    text_to_type = " ".join(SAMPLES[sample_number:] + SAMPLES[:sample_number])

    sample_box.config(state="normal")
    sample_box.delete("1.0", "end")
    sample_box.insert("1.0", text_to_type)
    sample_box.tag_add("cursor", "1.0")
    sample_box.config(state="disabled")
    sample_box.yview_moveto(0)

    time_label.config(text=f"Time: {time_left}")
    result_label.config(text="Start typing to begin.")
    high_score_label.config(text=f"High score: {read_high_score()} WPM")


def key_pressed(event):
    global timer
    position = len(typed)
    if time_left == 0 or position >= len(text_to_type):
        return

    if event.keysym == "BackSpace" and position > 0:
        typed.pop()
        sample_box.tag_remove("cursor", f"1.0+{position}c")
        position -= 1
        sample_box.tag_remove("correct", f"1.0+{position}c")
        sample_box.tag_remove("wrong", f"1.0+{position}c")
    elif event.char and event.char.isprintable():
        if timer is None:
            timer = window.after(1000, count_down)
            result_label.config(text="Go!")
        correct = event.char == text_to_type[position]
        typed.append(correct)
        sample_box.tag_remove("cursor", f"1.0+{position}c")
        sample_box.tag_add("correct" if correct else "wrong", f"1.0+{position}c")
        position += 1
    else:
        return

    sample_box.tag_add("cursor", f"1.0+{position}c")
    # Scroll a little ahead so the next line is always visible.
    sample_box.see(f"1.0+{position + 60}c")


def count_down():
    global time_left, timer
    time_left -= 1
    time_label.config(text=f"Time: {time_left}")
    if time_left > 0:
        timer = window.after(1000, count_down)
    else:
        show_result()


def show_result():
    # A "word" counts as 5 characters. Only correct characters score.
    wpm = round(sum(typed) / 5 / (TEST_SECONDS / 60))
    accuracy = round(100 * sum(typed) / max(len(typed), 1))
    message = f"Time's up! {wpm} WPM, {accuracy}% accuracy (average is 40 WPM)."

    if wpm > read_high_score():
        with open(SCORE_FILE, "w") as file:
            file.write(str(wpm))
        message += "\nNew high score!"
        high_score_label.config(text=f"High score: {wpm} WPM")

    result_label.config(text=message)


# ---------------------------- UI SETUP ------------------------------- #
window = tk.Tk()
window.title("Typing Speed Test")
window.config(padx=30, pady=20)

tk.Label(text="Typing Speed Test", font=("Arial", 22, "bold")).pack()
time_label = tk.Label(font=FONT)
time_label.pack(pady=10)

sample_box = tk.Text(width=60, height=6, wrap="word", font=FONT,
                     padx=10, pady=10, takefocus=False)
sample_box.pack()
sample_box.tag_config("correct", foreground="green")
sample_box.tag_config("wrong", foreground="red", background="pink")
sample_box.tag_config("cursor", background="yellow")
sample_box.bind("<Button-1>", lambda event: "break")  # no clicking in the text

result_label = tk.Label(font=("Arial", 13))
result_label.pack(pady=10)
high_score_label = tk.Label(font=("Arial", 12))
high_score_label.pack()
tk.Button(text="Restart", command=restart, takefocus=False).pack(pady=10)

window.bind("<Key>", key_pressed)

restart()
window.mainloop()
