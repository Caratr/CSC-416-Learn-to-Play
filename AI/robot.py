import random
from basic_environment import BOARD_HEIGHT, BOARD_WIDTH

class Robot:
    def __init__(self):
        self.q_table = {} # robot's game memory

        # learning rates
        self.learning_rate = 0.05 # how fast the robot adjusts its opinion
        self.discount_factor = 0.99 # how much robot favors immediate vs future rewards
        self.epsilon = 1.0 # how often the robot explores randomly

        # action options
        self.actions = ["up", "down", "left", "right"]

    def get_q_values(self, state):
        if state not in self.q_table:
            self.q_table[state] = {
                action: 0.0 for action in self.actions
            }

        return self.q_table[state]

    def next_move(self, state, game):
        q_values = self.get_q_values(state)

        safe_moves = []


        for action in self.actions:

            reverse = {
                "up": "down",
                "down": "up",
                "left": "right",
                "right": "left"
            }

            if action == reverse[game.direction]:
                continue

            x, y = game.snake[0]

            moves = {
                "up": (0, -1),
                "down": (0, 1),
                "left": (-1, 0),
                "right": (1, 0)
            }

            dx, dy = moves[action]
            next_space = (x + dx, y + dy)

            if not (0 <= next_space[0] < BOARD_WIDTH and
                    0 <= next_space[1] < BOARD_HEIGHT):
                continue

            ate_apple = next_space == game.apple
            check_body = game.snake if ate_apple else game.snake[:-1]

            if next_space in check_body:
                continue

            safe_moves.append(action)

        if not safe_moves:
            return random.choice(self.actions)

        # allows robot to make random moves sometimes
        if random.random() < self.epsilon:
            return random.choice(safe_moves)

        # robot chooses the move that's the best choice otherwise
        best_value = max(q_values[action] for action in safe_moves)

        best_moves = [
            action for action in safe_moves
            if q_values[action] == best_value
        ]

        return random.choice(best_moves)

    def learn(self, state, action, reward, next_state, done):
        current_values = self.get_q_values(state)
        old_value = current_values[action]

        if done:
            future_value = 0
        else:
            next_values = self.get_q_values(next_state)
            future_value = max(next_values.values())

        # updates q_learning
        new_value = old_value + self.learning_rate * (
            reward + self.discount_factor * future_value - old_value
        )

        current_values[action] = new_value

    # makes robot slowly use less random moves to more learned moves
    def reduce_exploration(self):
        self.epsilon = max(0.01, self.epsilon * 0.9995)