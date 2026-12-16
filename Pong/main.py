"""Comet Quarry: bounce the comet off your sled to mine every block."""
import time
import turtle
from pathlib import Path

import game as rules
from levels import LEVELS

STEP_SECONDS = 1 / 60  # the rules advance in fixed steps of this length
FRAME_MS = 10
HIGH_SCORE_FILE = Path(__file__).with_name("highscore.txt")
BRICK_COLORS = {1: "#2ec4b6", 2: "#ff9f1c", 3: "#e83f6f"}


def load_high_score():
    try:
        return int(HIGH_SCORE_FILE.read_text())
    except (OSError, ValueError):
        return 0


def make_turtle(shape="classic", color="white"):
    pen = turtle.Turtle(shape)
    pen.penup()
    pen.color(color)
    return pen


def stretched_square(color, width, height):
    pen = make_turtle("square", color)
    pen.shapesize(stretch_wid=height / 20, stretch_len=width / 20)
    return pen


class App:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(width=840, height=660)
        self.screen.bgcolor("#14112b")
        self.screen.title("Comet Quarry")
        self.screen.tracer(0)  # we redraw by hand once per frame

        self.game = rules.Game()
        self.high_score = load_high_score()
        self.held = set()
        self.drawn_bricks = None
        self.drawn_text = None
        self.last_time = time.perf_counter()
        self.unplayed = 0.0  # seconds of game time still to simulate

        self._draw_walls()
        self.paddle = stretched_square("#f4f1de", rules.PADDLE_WIDTH, rules.PADDLE_HEIGHT)
        self.ball = make_turtle("circle", "#ffe66d")
        self.brick_pen = stretched_square("white", rules.BRICK_WIDTH, rules.BRICK_HEIGHT)
        self.brick_pen.hideturtle()
        self.text_pen = make_turtle()
        self.text_pen.hideturtle()
        self._bind_keys()

    def _draw_walls(self):
        pen = make_turtle(color="#5c548a")
        pen.hideturtle()
        pen.pensize(4)
        pen.goto(rules.LEFT, rules.BOTTOM)
        pen.pendown()
        for x, y in ((rules.LEFT, rules.TOP), (rules.RIGHT, rules.TOP), (rules.RIGHT, rules.BOTTOM)):
            pen.goto(x, y)

    def _bind_keys(self):
        for key, direction in (("Left", -1), ("a", -1), ("Right", 1), ("d", 1)):
            self.screen.onkeypress(lambda d=direction, k=key: self.held.add((k, d)), key)
            self.screen.onkeyrelease(lambda d=direction, k=key: self.held.discard((k, d)), key)
        self.screen.onkeypress(self.game.launch, "space")
        self.screen.onkeypress(self.game.toggle_pause, "p")
        self.screen.onkeypress(self.game.restart, "r")
        self.screen.listen()

    def direction(self):
        total = sum({d for _, d in self.held})
        return max(-1, min(1, total))

    def draw(self):
        game = self.game
        self.paddle.goto(game.paddle_x, rules.PADDLE_Y)
        self.ball.goto(game.ball_x, game.ball_y)

        bricks = [(b.x, b.y, b.hits) for b in game.bricks]
        if bricks != self.drawn_bricks:  # redraw only when a block changes
            self.brick_pen.clearstamps()
            for x, y, hits in bricks:
                self.brick_pen.color(BRICK_COLORS[hits])
                self.brick_pen.goto(x, y)
                self.brick_pen.stamp()
            self.drawn_bricks = bricks

        text = (game.score, self.high_score, game.lives, game.level, game.state, game.paused)
        if text != self.drawn_text:
            self._draw_text()
            self.drawn_text = text
        self.screen.update()

    def _write(self, x, y, message, size=16, align="center"):
        self.text_pen.goto(x, y)
        self.text_pen.write(message, align=align, font=("Courier", size, "bold"))

    def _draw_text(self):
        game = self.game
        self.text_pen.clear()
        self._write(rules.LEFT, 268, f"Score {game.score}  Best {self.high_score}", align="left")
        self._write(rules.RIGHT, 268, f"Lives {game.lives}", align="right")
        self._write(120, 268, LEVELS[game.level][0])

        if game.paused:
            message = "Paused - press P"
        else:
            message = {
                "ready": "Space: launch    Arrows / A D: move",
                "won": "Quarry cleared!  Press R",
                "lost": "Game over.  Press R",
                "playing": "",
            }[game.state]
        self._write(0, -60, message, size=20)

    def tick(self):
        # Timers are often late, so run as many steps as real time calls for.
        now = time.perf_counter()
        self.unplayed += min(now - self.last_time, 0.1)  # no big jump after a stall
        self.last_time = now
        while self.unplayed >= STEP_SECONDS:
            self.game.update(self.direction())
            self.unplayed -= STEP_SECONDS
        if self.game.score > self.high_score:
            self.high_score = self.game.score
        if self.game.state in ("won", "lost"):
            self.save_high_score()
        self.draw()
        self.screen.ontimer(self.tick, FRAME_MS)

    def save_high_score(self):
        if self.high_score > load_high_score():
            HIGH_SCORE_FILE.write_text(str(self.high_score))

    def run(self):
        try:
            self.tick()
            self.screen.mainloop()
        finally:
            self.save_high_score()  # also keeps the score if you quit mid-game


if __name__ == "__main__":
    try:
        App().run()
    except (turtle.Terminator, turtle.TclError):
        pass  # the window was closed
