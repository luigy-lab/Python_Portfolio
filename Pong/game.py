"""Game rules and physics. No turtle code here, so it can be tested on its own."""
import math
import random

from levels import LEVELS

LEFT, RIGHT, TOP, BOTTOM = -390, 390, 250, -300
BALL_RADIUS = 10
PADDLE_Y, PADDLE_WIDTH, PADDLE_HEIGHT, PADDLE_SPEED = -250, 110, 16, 11
BRICK_WIDTH, BRICK_HEIGHT = 72, 22
START_SPEED, SPEED_PER_LEVEL, SPEED_PER_HIT, MAX_SPEED = 6.0, 0.5, 0.04, 10.0
MAX_BOUNCE_ANGLE, MIN_BOUNCE_ANGLE = 60, 8  # degrees away from straight up
START_LIVES = 3
POINTS_PER_HIT = 10


class Brick:
    def __init__(self, x, y, hits):
        self.x, self.y, self.hits = x, y, hits

    def touches(self, x, y):
        return (abs(x - self.x) < BRICK_WIDTH / 2 + BALL_RADIUS
                and abs(y - self.y) < BRICK_HEIGHT / 2 + BALL_RADIUS)


def build_level(number):
    _, rows = LEVELS[number]
    return [Brick(-342 + column * 76, 200 - row * 26, int(cell))
            for row, line in enumerate(rows)
            for column, cell in enumerate(line)
            if cell != "."]


class Game:
    def __init__(self):
        self.restart()

    def restart(self):
        self.score = 0
        self.lives = START_LIVES
        self.paused = False
        self.load_level(0)

    def load_level(self, number):
        self.level = number
        self.bricks = build_level(number)
        self.speed = START_SPEED + number * SPEED_PER_LEVEL
        self.paddle_x = 0
        self.reset_ball()

    def reset_ball(self):
        """Put the ball back on the paddle and wait for a launch."""
        self.state = "ready"  # ready, playing, won or lost
        self.ball_x = self.paddle_x
        self.ball_y = PADDLE_Y + PADDLE_HEIGHT / 2 + BALL_RADIUS
        self.vx = self.vy = 0

    def aim(self, degrees):
        """Send the ball upwards, `degrees` to the right of vertical."""
        self.vx = self.speed * math.sin(math.radians(degrees))
        self.vy = self.speed * math.cos(math.radians(degrees))

    def launch(self):
        if self.state == "ready" and not self.paused:
            self.aim(random.choice((-1, 1)) * random.uniform(20, 45))
            self.state = "playing"

    def toggle_pause(self):
        if self.state in ("ready", "playing"):
            self.paused = not self.paused

    def update(self, direction):
        """Advance one frame. `direction` is -1 (left), 0 or 1 (right)."""
        if self.paused or self.state in ("won", "lost"):
            return
        limit = RIGHT - PADDLE_WIDTH / 2
        self.paddle_x = max(-limit, min(limit, self.paddle_x + direction * PADDLE_SPEED))
        if self.state == "ready":
            self.ball_x = self.paddle_x
            return
        # Move in small steps so a fast ball cannot skip through a block.
        steps = math.ceil(self.speed / 4)
        for _ in range(steps):
            self._step(1 / steps)
            if self.state != "playing" or not self.bricks:
                break
        if not self.bricks:
            self._finish_level()

    def _step(self, fraction):
        # One axis at a time: whichever move caused the overlap is the one to reverse.
        old_x = self.ball_x
        self.ball_x += self.vx * fraction
        if self._hit_brick():
            self.ball_x, self.vx = old_x, -self.vx
        elif self.ball_x < LEFT + BALL_RADIUS:
            self.ball_x, self.vx = LEFT + BALL_RADIUS, abs(self.vx)
        elif self.ball_x > RIGHT - BALL_RADIUS:
            self.ball_x, self.vx = RIGHT - BALL_RADIUS, -abs(self.vx)

        old_y = self.ball_y
        self.ball_y += self.vy * fraction
        if self._hit_brick():
            self.ball_y, self.vy = old_y, -self.vy
        elif self.ball_y > TOP - BALL_RADIUS:
            self.ball_y, self.vy = TOP - BALL_RADIUS, -abs(self.vy)

        self._check_paddle()
        if self.ball_y < BOTTOM - BALL_RADIUS:
            self._lose_life()

    def _hit_brick(self):
        for brick in self.bricks:
            if brick.touches(self.ball_x, self.ball_y):
                brick.hits -= 1
                self.score += POINTS_PER_HIT
                self.speed = min(MAX_SPEED, self.speed + SPEED_PER_HIT)
                if brick.hits == 0:
                    self.bricks.remove(brick)
                return True
        return False

    def _check_paddle(self):
        reach_x = PADDLE_WIDTH / 2 + BALL_RADIUS
        reach_y = PADDLE_HEIGHT / 2 + BALL_RADIUS
        offset = self.ball_x - self.paddle_x
        # Only a falling ball in the upper half of the paddle counts.
        if self.vy < 0 and abs(offset) <= reach_x and 0 <= self.ball_y - PADDLE_Y <= reach_y:
            self.ball_y = PADDLE_Y + reach_y
            # Where it lands on the paddle decides the angle it leaves at.
            angle = offset / reach_x * MAX_BOUNCE_ANGLE
            if abs(angle) < MIN_BOUNCE_ANGLE:
                angle = math.copysign(MIN_BOUNCE_ANGLE, self.vx)
            self.aim(angle)

    def _lose_life(self):
        self.lives -= 1
        if self.lives == 0:
            self.state = "lost"
        else:
            self.reset_ball()

    def _finish_level(self):
        if self.level + 1 == len(LEVELS):
            self.state = "won"
        else:
            self.load_level(self.level + 1)
