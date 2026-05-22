from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from enum import Enum

import pygame


CELL_SIZE = 24
GRID_WIDTH = 30
GRID_HEIGHT = 22
SIDEBAR_HEIGHT = 56
WINDOW_WIDTH = CELL_SIZE * GRID_WIDTH
WINDOW_HEIGHT = CELL_SIZE * GRID_HEIGHT + SIDEBAR_HEIGHT
FPS = 12

BACKGROUND = (15, 23, 42)
GRID = (30, 41, 59)
SNAKE_HEAD = (34, 197, 94)
SNAKE_BODY = (22, 163, 74)
FOOD = (244, 63, 94)
TEXT = (226, 232, 240)
MUTED = (148, 163, 184)


@dataclass(frozen=True)
class Point:
    x: int
    y: int


class Direction(Enum):
    UP = Point(0, -1)
    DOWN = Point(0, 1)
    LEFT = Point(-1, 0)
    RIGHT = Point(1, 0)


OPPOSITE = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}


class SnakeGame:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Py Snake")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("dejavusans", 26)
        self.small_font = pygame.font.SysFont("dejavusans", 18)
        self.reset()

    def reset(self) -> None:
        center = Point(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.snake = [center, Point(center.x - 1, center.y), Point(center.x - 2, center.y)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.score = 0
        self.game_over = False
        self.food = self.spawn_food()

    def spawn_food(self) -> Point:
        occupied = set(self.snake)
        free_cells = [
            Point(x, y)
            for y in range(GRID_HEIGHT)
            for x in range(GRID_WIDTH)
            if Point(x, y) not in occupied
        ]
        if not free_cells:
            self.game_over = True
            return self.snake[0]
        return random.choice(free_cells)

    def run(self) -> None:
        while True:
            self.handle_events()
            if not self.game_over:
                self.update()
            self.draw()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def handle_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit(0)
        if self.game_over and key == pygame.K_SPACE:
            self.reset()
            return

        keymap = {
            pygame.K_UP: Direction.UP,
            pygame.K_w: Direction.UP,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_s: Direction.DOWN,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_a: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT,
            pygame.K_d: Direction.RIGHT,
        }
        if key in keymap:
            requested = keymap[key]
            if requested != OPPOSITE[self.direction]:
                self.next_direction = requested

    def update(self) -> None:
        self.direction = self.next_direction
        head = self.snake[0]
        step = self.direction.value
        new_head = Point(head.x + step.x, head.y + step.y)

        if self.is_collision(new_head):
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def is_collision(self, point: Point) -> bool:
        outside = point.x < 0 or point.x >= GRID_WIDTH or point.y < 0 or point.y >= GRID_HEIGHT
        return outside or point in self.snake

    def draw(self) -> None:
        self.screen.fill(BACKGROUND)
        self.draw_header()
        self.draw_grid()
        self.draw_cell(self.food, FOOD)

        for index, segment in enumerate(self.snake):
            color = SNAKE_HEAD if index == 0 else SNAKE_BODY
            self.draw_cell(segment, color)

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def draw_header(self) -> None:
        pygame.draw.rect(self.screen, (2, 6, 23), (0, 0, WINDOW_WIDTH, SIDEBAR_HEIGHT))
        title = self.font.render(f"Snake  Score: {self.score}", True, TEXT)
        hint = self.small_font.render("WASD/Arrows to move, Esc to quit", True, MUTED)
        self.screen.blit(title, (16, 8))
        self.screen.blit(hint, (16, 34))

    def draw_grid(self) -> None:
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRID, (x, SIDEBAR_HEIGHT), (x, WINDOW_HEIGHT))
        for y in range(SIDEBAR_HEIGHT, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRID, (0, y), (WINDOW_WIDTH, y))

    def draw_cell(self, point: Point, color: tuple[int, int, int]) -> None:
        rect = pygame.Rect(
            point.x * CELL_SIZE + 2,
            point.y * CELL_SIZE + SIDEBAR_HEIGHT + 2,
            CELL_SIZE - 4,
            CELL_SIZE - 4,
        )
        pygame.draw.rect(self.screen, color, rect, border_radius=7)

    def draw_game_over(self) -> None:
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((2, 6, 23, 180))
        self.screen.blit(overlay, (0, 0))

        message = self.font.render("Game over", True, TEXT)
        restart = self.small_font.render("Press Space to restart", True, MUTED)
        self.screen.blit(message, message.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 18)))
        self.screen.blit(restart, restart.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 18)))


if __name__ == "__main__":
    SnakeGame().run()
