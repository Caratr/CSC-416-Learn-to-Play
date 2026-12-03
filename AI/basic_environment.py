import random

BOARD_WIDTH = 25
BOARD_HEIGHT = 20

class GameEnvironment:
    def __init__(self):
        self.reset()

    def reset(self):
        self.snake = [(5, 5)]
        self.direction = "down"
        self.score = 0
        self.done = False

        self.place_apple()

        return self.get_state()

    def place_apple(self):
        while True:
            self.apple = (random.randrange(BOARD_WIDTH), random.randrange(BOARD_HEIGHT))

            if self.apple not in self.snake:
                break

    def get_state(self):
        x, y = self.snake[0]

        moves = {
            "up": (0, -1),
            "down": (0, 1),
            "left": (-1, 0),
            "right": (1, 0)
        }

        dx, dy = moves[self.direction]

        # danger in front of snake
        front = (x + dx, y + dy)

        left_moves = {
            "up": (-1, 0),
            "down": (1,0),
            "left": (0, 1),
            "right": (0, -1)
        }

        lx, ly = left_moves[self.direction]

        # danger to the left of the snake
        left = (x + lx, y + ly)

        # danger to the right of the snake
        right = (x - lx, y - ly)

        def danger(position):
            px, py = position
            if not (0 <= px < BOARD_WIDTH and 0 <= py < BOARD_HEIGHT):
                return 1

            if position in self.snake[:-1]:
                return 1

            return 0

        distance_left = x
        distance_right = BOARD_WIDTH - 1 - x
        distance_up = y
        distance_down = BOARD_HEIGHT - 1 - y

        return (
            danger(front),
            danger(left),
            danger(right),

            int(self.direction == "up"),
            int (self.direction == "down"),
            int(self.direction == "left"),
            int(self.direction == "right"),

            int(self.apple[0] < x),
            int(self.apple[0] > x),
            int(self.apple[1] < y),
            int(self.apple[1] > y),

            int(distance_left < 3),
            int(distance_right < 3),
            int(distance_up < 3),
            int(distance_down < 3),
        )

    def step(self, action):
        if self.done:
            raise RuntimeError("Game Over")

        # so that snake can't go backwards
        reverse = {
            "up": "down",
            "down": "up",
            "left": "right",
            "right": "left"
        }

        if action != reverse[self.direction]:
            self.direction = action

        x, y = self.snake[0]

        moves = {
            "up": (0, -1),
            "down": (0, 1),
            "left": (-1, 0),
            "right": (1, 0)
        }

        dx, dy = moves[self.direction]
        next_space = (x + dx, y + dy)

        # checks if the snake ran into the wall
        if not (0 <= next_space[0] < BOARD_WIDTH and 0 <= next_space[1] < BOARD_HEIGHT):
            self.done = True 
            return self.get_state(), -20, True

        # checks if snake ate apple
        ate_apple = next_space == self.apple

        # moves tail during movement, unless apple is eaten
        check_body = self.snake if ate_apple else self.snake[:-1]

        # check if snake ran into tail
        if next_space in check_body:
            self.done = True
            return self.get_state(), -20, True

        self.snake.insert(0, next_space)

        if ate_apple:
            self.score += 1
            reward = 10
            self.place_apple()
        else:
            self.snake.pop()
            reward = -0.05

        return self.get_state(), reward, self.done