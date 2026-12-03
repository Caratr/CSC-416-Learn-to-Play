import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, PROJECT_ROOT)

import pygame

from basic_environment import GameEnvironment
from robot import Robot

from src.core.state_machine import GameEngine, State
from src.core.resource_manager import ResourceManager
from src.core.playing_state import PlayingState

PLAYS = 10000
GAMES_PER_PLAY = 100
GAMES_PER_FRAME = 1

class Training(State):
    def __init__(self, engine, robot):
        super().__init__(engine)

        self.robot = robot

        self.games_done = 0
        self.scores = []

        self.best_score = -1
        self.best_reward = 0
        self.best_game = []        

        self.finished = False
        
        self.font = pygame.font.SysFont('arial', 35, bold=True)
        self.small_font = pygame.font.SysFont('arial', 25)

    def record_play(self, game):
        snake_positions = [(x, y) for x, y in game.snake]

        apple_position = game.apple

        return (snake_positions, apple_position, game.score)

    def play_game(self):
        game = GameEnvironment()
        state = game.reset()
        tot_reward = 0
        steps = 0

        game_history = []

        game_history.append(self.record_play(game))

        while not game.done and steps < 2000:
            action = self.robot.next_move(state, game)

            next_state, reward, done = game.step(action)

            game_history.append(self.record_play(game))

            self.robot.learn(state, action, reward, next_state, done)

            state = next_state

            tot_reward += reward
            steps += 1

        self.robot.reduce_exploration()

        self.games_done += 1
        self.scores.append(game.score)

        if game.score > self.best_score:
            self.best_score = game.score
            self.best_reward = tot_reward
            self.best_game = game_history.copy()

        if (self.games_done % GAMES_PER_PLAY == 0 or self.games_done == PLAYS):
            self.finish_training_block()

    def finish_training_block(self):
        if not self.scores:
            return

        average_score = (sum(self.scores) / len(self.scores))

        print(
            "Game:", self.games_done, "| Avg Score:", round(average_score, 2),
            "| Best Score:", self.best_score, "| Reward:", round(self.best_reward, 2),
            "| Exploration:", round(self.robot.epsilon, 3)
        )

        print("Recorded frames:", len(self.best_game))

        if self.best_game:
            playing_state = self.engine.states['playing']

            print("Starting replay")
            print("Frames:", len(self.best_game))

            playing_state.start_replay(self.best_game)

            self.engine.change_state('playing')

        self.block_scores = []

        self.best_score = -1
        self.best_reward = 0
        self.best_game = []

    def update(self):
        if self.finished:
            return

        games_this_frame = 0

        while (games_this_frame < GAMES_PER_FRAME and self.games_done < PLAYS):
            self.play_game()

            games_this_frame += 1

            if self.engine.current_state != self:
                return 

        if self.games_done >= PLAYS:
            self.finished = True

            print("States learned:", len(self.robot.q_table))

    def draw(self, surface):
        surface.fill((15, 15, 25))

        title = self.font.render("SNAKE AI TRAINING", True, (0, 255, 100))

        surface.blit(
            title,
            (surface.get_width() // 2 - title.get_width() // 2, 250)
        )

        progress = self.small_font.render(
            f"Game: {self.games_done} / {PLAYS}",
            True,
            (255, 255, 255)
        )

        surface.blit(
            progress,
            (surface.get_width() // 2 - progress.get_width() // 2, 330)
        )

        epsilon = self.small_font.render(
            f"Exploration: {self.robot.epsilon:.3f}",
            True,
            (255, 255, 255)
        )

        surface.blit(
            epsilon,
            (surface.get_width() // 2 - epsilon.get_width() // 2, 380)
        )

        if self.finished:
            complete = self.font.render(
                "Training complete",
                True,
                (0, 255, 100)
            )

            surface.blit(
                complete,
                (surface.get_width() // 2 - complete.get_width() // 2, 470)
            )

if __name__ == "__main__":
    robot = Robot()
    engine = GameEngine()

    resource_manager = ResourceManager()

    resource_manager.load_image(
        'background',
        'resources/images/background.jpg'
    )

    resource_manager.load_image(
        'block',
        'resources/images/block.jpg'
    )

    resource_manager.load_image(
        'apple',
        'resources/images/Apple.png',
        has_transparency=True
    )

    try:

        pygame.mixer.music.load(
            'resources/sounds/bg_music_1.mp3'
        )

        pygame.mixer.music.play(-1, 0)

    except Exception as e:

        print("Could not load background music:", e)

    engine.states['playing'] = PlayingState(
        engine, resource_manager
    )

    engine.states['training'] = Training(
        engine, robot
    )

    engine.change_state('training')

    engine.run()