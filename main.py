"""Snake and Apple Game - built with Python and pygame.

Controls:
    Arrow keys  - move the snake
    Enter       - play again after game over
    Escape      - quit
"""

import math
import os
import random
import sys

import pygame
from pygame.locals import (
    KEYDOWN,
    MOUSEBUTTONDOWN,
    QUIT,
    K_ESCAPE,
    K_RETURN,
    K_LEFT,
    K_RIGHT,
    K_UP,
    K_DOWN,
    K_s,
)

# ---------------------------------------------------------------- settings
SIZE = 48                      # size of one block (snake segment / apple)
WIDTH, HEIGHT = 1000, 800      # window size
MIN_WIDTH, MIN_HEIGHT = 720, 520
HEADER_HEIGHT = 100
FOOTER_HEIGHT = 44
SIDE_PADDING = 32
FPS = 8                        # game speed (higher = faster snake)
SETTINGS_RESUME_DELAY_MS = 3000
UNIVERSITY_NAME = "THE ISLAMIA UNIVERSITY OF BAHAWALPUR"
STUDENT_NAME = "ABU BAKER AFZAL"

SNAKE_PALETTES = {
    "Mint": ((23, 137, 119), (39, 208, 160), (48, 239, 191), (104, 255, 203), (166, 255, 224)),
    "Cyan": ((20, 118, 155), (35, 183, 226), (36, 206, 255), (112, 231, 255), (178, 246, 255)),
    "Purple": ((99, 67, 159), (148, 101, 225), (176, 120, 255), (207, 172, 255), (232, 213, 255)),
    "Pink": ((157, 57, 111), (222, 79, 151), (255, 91, 166), (255, 151, 196), (255, 199, 222)),
    "Gold": ((153, 111, 32), (222, 165, 48), (255, 194, 44), (255, 220, 112), (255, 238, 176)),
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE_DIR, "resources")


def res(name):
    """Full path of a file inside the resources folder."""
    return os.path.join(RES, name)


class GameOver(Exception):
    """Raised when the snake hits itself or a wall."""


# ------------------------------------------------------------------- apple
class Apple:
    def __init__(self, screen):
        self.screen = screen
        self.x = 3 * SIZE
        self.y = 3 * SIZE

    def draw(self, offset):
        x = offset[0] + self.x
        y = offset[1] + self.y
        pulse = (math.sin(pygame.time.get_ticks() / 220) + 1) / 2
        center = (x + SIZE // 2, y + SIZE // 2 + 2)
        pygame.draw.circle(self.screen, (255, 91, 112), center, 18 + round(pulse * 2), 1)
        pygame.draw.ellipse(self.screen, (32, 13, 30), (x + 7, y + 9, 28, 27))
        pygame.draw.ellipse(self.screen, (255, 76, 105), (x + 7, y + 5, 27, 28))
        pygame.draw.ellipse(self.screen, (255, 139, 151), (x + 11, y + 8, 8, 7))
        pygame.draw.line(self.screen, (122, 82, 54), (x + 21, y + 7), (x + 23, y + 1), 3)
        pygame.draw.ellipse(self.screen, (101, 235, 180), (x + 22, y + 2, 10, 5))

    def move(self, snake, columns, rows):
        """Put the apple on a random free cell (never on the snake)."""
        while True:
            x = random.randint(0, columns - 1) * SIZE
            y = random.randint(0, rows - 1) * SIZE
            if (x, y) not in zip(snake.x, snake.y):
                self.x, self.y = x, y
                return


# ------------------------------------------------------------------- snake
class Snake:
    def __init__(self, screen, palette):
        self.screen = screen
        self.palette = palette
        self.direction = "down"
        self.length = 1
        self.x = [SIZE]
        self.y = [SIZE]

    def set_direction(self, new_dir):
        opposite = {"left": "right", "right": "left", "up": "down", "down": "up"}
        # snake cannot instantly turn back on itself
        if self.length > 1 and opposite[self.direction] == new_dir:
            return
        self.direction = new_dir

    def walk(self):
        for i in range(self.length - 1, 0, -1):     # body follows the head
            self.x[i] = self.x[i - 1]
            self.y[i] = self.y[i - 1]

        if self.direction == "left":
            self.x[0] -= SIZE
        elif self.direction == "right":
            self.x[0] += SIZE
        elif self.direction == "up":
            self.y[0] -= SIZE
        elif self.direction == "down":
            self.y[0] += SIZE

    def draw(self, offset):
        for i in range(self.length):
            x = offset[0] + self.x[i] + 3
            y = offset[1] + self.y[i] + 3
            rect = pygame.Rect(x, y, SIZE - 6, SIZE - 6)
            outer = self.palette[2] if i == 0 else self.palette[0]
            inner = self.palette[3] if i == 0 else self.palette[1]
            pygame.draw.rect(self.screen, outer, rect.inflate(2, 2), border_radius=11)
            pygame.draw.rect(self.screen, inner, rect, border_radius=9)
            pygame.draw.line(self.screen, self.palette[4], (x + 8, y + 5), (x + 18, y + 5), 2)

            if i == 0:
                eye_offsets = {
                    "left": ((-6, -6), (-6, 6)),
                    "right": ((6, -6), (6, 6)),
                    "up": ((-6, -6), (6, -6)),
                    "down": ((-6, 6), (6, 6)),
                }
                center = (x + rect.width // 2, y + rect.height // 2)
                for eye_x, eye_y in eye_offsets[self.direction]:
                    eye = (center[0] + eye_x, center[1] + eye_y)
                    pygame.draw.circle(self.screen, (240, 255, 250), eye, 3)
                    pygame.draw.circle(self.screen, (14, 53, 53), eye, 1)

    def grow(self):
        self.length += 1
        self.x.append(-SIZE)
        self.y.append(-SIZE)


# -------------------------------------------------------------------- game
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake and Apple Game")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.snake_palette = "Mint"
        self.settings_open = False
        self.settings_button_rect = pygame.Rect(0, 0, 0, 0)
        self.color_button_rects = {}
        self.sound_button_rect = pygame.Rect(0, 0, 0, 0)
        self.settings_close_rect = pygame.Rect(0, 0, 0, 0)
        self.game_over = False
        self.countdown_until = None
        self.resize(WIDTH, HEIGHT)
        self.best_score = 0

        self.audio_available = False
        self.sound_enabled = True
        try:
            pygame.mixer.init()
            self.ding = pygame.mixer.Sound(res("ding.mp3"))
            self.crash = pygame.mixer.Sound(res("crash.mp3"))
            pygame.mixer.music.load(res("bg_music_1.mp3"))
            pygame.mixer.music.play(-1)
            self.audio_available = True
        except pygame.error:
            self.audio_available = False

        self.reset()

    def resize(self, width, height):
        width = max(MIN_WIDTH, width)
        height = max(MIN_HEIGHT, height)
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        self.columns = max(8, (width - SIDE_PADDING * 2) // SIZE)
        available_height = height - HEADER_HEIGHT - FOOTER_HEIGHT - 64
        self.rows = max(6, available_height // SIZE)
        self.board_width = self.columns * SIZE
        self.board_height = self.rows * SIZE
        self.board_x = (width - self.board_width) // 2
        self.board_y = HEADER_HEIGHT + 2 + (height - HEADER_HEIGHT - FOOTER_HEIGHT - 28 - self.board_height) // 2
        self.board_rect = pygame.Rect(self.board_x, self.board_y, self.board_width, self.board_height)

        self.ui_background = pygame.Surface((width, height))
        for y in range(height):
            ratio = y / max(1, height - 1)
            color = (
                round(3 + 3 * ratio),
                round(13 + 8 * ratio),
                round(31 + 16 * ratio),
            )
            pygame.draw.line(self.ui_background, color, (0, y), (width, y))

        pygame.draw.polygon(
            self.ui_background,
            (5, 24, 49),
            ((width * 0.43, 0), (width * 0.51, 0), (width * 0.39, HEADER_HEIGHT)),
        )
        pygame.draw.polygon(
            self.ui_background,
            (4, 20, 42),
            ((width * 0.49, 0), (width * 0.55, 0), (width * 0.43, HEADER_HEIGHT)),
        )

        self.board_background = pygame.Surface((self.board_width, self.board_height))
        for y in range(self.board_height):
            ratio = y / max(1, self.board_height - 1)
            color = (1, round(12 + 5 * ratio), round(23 + 8 * ratio))
            pygame.draw.line(self.board_background, color, (0, y), (self.board_width, y))
        pygame.draw.polygon(
            self.board_background,
            (4, 20, 37),
            ((self.board_width - 140, 0), (self.board_width, 0), (self.board_width, 140)),
        )
        pygame.draw.polygon(
            self.board_background,
            (3, 19, 35),
            ((0, self.board_height - 130), (0, self.board_height), (130, self.board_height)),
        )
        self.board_grid = pygame.Surface((self.board_width, self.board_height), pygame.SRCALPHA)
        for x in range(0, self.board_width, SIZE):
            pygame.draw.line(self.board_grid, (0, 142, 171, 53), (x, 0), (x, self.board_height))
        for y in range(0, self.board_height, SIZE):
            pygame.draw.line(self.board_grid, (0, 142, 171, 53), (0, y), (self.board_width, y))
        self.border_glow = pygame.Surface((width, height), pygame.SRCALPHA)

        compact = width < 900
        self.title_font = pygame.font.SysFont("arial", 33 if compact else 48, bold=True, italic=True)
        self.font = pygame.font.SysFont("arial", 22 if compact else 28, bold=True)
        self.small_font = pygame.font.SysFont("arial", 10 if compact else 13, bold=True)
        self.name_font = pygame.font.SysFont("arial", 22, bold=True)
        self.game_over_font = pygame.font.SysFont("arial", 34, bold=True)

        if hasattr(self, "snake"):
            self.snake.screen = self.screen
            self.apple.screen = self.screen

    def reset(self):
        self.game_over = False
        self.countdown_until = None
        self.snake = Snake(self.screen, SNAKE_PALETTES[self.snake_palette])
        self.apple = Apple(self.screen)
        self.apple.move(self.snake, self.columns, self.rows)

    @property
    def score(self):
        return self.snake.length - 1

    def play_sound(self, sound):
        if self.audio_available and self.sound_enabled:
            sound.play()

    def toggle_sound(self):
        if not self.audio_available:
            return
        self.sound_enabled = not self.sound_enabled
        if self.sound_enabled:
            if not self.game_over:
                pygame.mixer.music.unpause()
        else:
            pygame.mixer.music.pause()

    def start_resume_countdown(self):
        self.countdown_until = pygame.time.get_ticks() + SETTINGS_RESUME_DELAY_MS

    def countdown_value(self, now=None):
        if self.countdown_until is None:
            return None
        if now is None:
            now = pygame.time.get_ticks()
        remaining = self.countdown_until - now
        if remaining <= 0:
            self.countdown_until = None
            return None
        return math.ceil(remaining / 1000)

    @staticmethod
    def hit(x1, y1, x2, y2):
        return x1 == x2 and y1 == y2

    def update(self):
        self.snake.walk()
        head_x, head_y = self.snake.x[0], self.snake.y[0]

        # snake eats apple
        if self.hit(head_x, head_y, self.apple.x, self.apple.y):
            self.play_sound(self.ding)
            self.snake.grow()
            self.best_score = max(self.best_score, self.score)
            self.apple.move(self.snake, self.columns, self.rows)

        # snake hits a wall
        if not (0 <= head_x < self.board_width and 0 <= head_y < self.board_height):
            self.play_sound(self.crash)
            raise GameOver

        # snake hits itself
        for i in range(1, self.snake.length):
            if self.hit(head_x, head_y, self.snake.x[i], self.snake.y[i]):
                self.play_sound(self.crash)
                raise GameOver

    def draw(self, countdown=None):
        self.draw_scene()
        if self.settings_open:
            self.draw_settings_panel()
        elif countdown is not None:
            self.draw_countdown(countdown)
        pygame.display.flip()

    def draw_scene(self):
        self.screen.blit(self.ui_background, (0, 0))

        compact = self.screen.get_width() < 900
        logo_size = 48 if compact else 64
        logo_y = 23 if compact else 20
        logo = pygame.Rect(SIDE_PADDING + 16, logo_y, logo_size, logo_size)
        pygame.draw.rect(self.screen, (0, 43, 62), logo.inflate(8, 8), border_radius=19)
        pygame.draw.rect(self.screen, (5, 23, 40), logo, border_radius=16)
        pygame.draw.rect(self.screen, (0, 220, 246), logo, 2, border_radius=16)
        logo_text = self.title_font.render("S", True, (116, 255, 226))
        self.screen.blit(logo_text, logo_text.get_rect(center=logo.center))

        title_shadow = self.title_font.render("SNAKE", True, (57, 91, 125))
        title = self.title_font.render("SNAKE", True, (242, 247, 255))
        subtitle = self.small_font.render(UNIVERSITY_NAME, True, (120, 190, 211))
        title_x = logo.right + 20
        self.screen.blit(title_shadow, (title_x + 2, (16 if not compact else 23) + 2))
        self.screen.blit(title, (title_x, 14 if not compact else 21))
        self.screen.blit(subtitle, (title_x + 2, 68 if not compact else 60))

        if compact:
            best_card = pygame.Rect(self.screen.get_width() - 306, 25, 122, 54)
            score_card = pygame.Rect(self.screen.get_width() - 176, 25, 160, 54)
            icon_center_y = best_card.centery
            label_x_offset = 43
            value_y_offset = 26
        else:
            best_card = pygame.Rect(self.screen.get_width() - 467, 15, 190, 72)
            score_card = pygame.Rect(self.screen.get_width() - 255, 15, 227, 72)
            icon_center_y = best_card.centery
            label_x_offset = 80
            value_y_offset = 36

        self.draw_score_card(best_card, (0, 203, 255), True)
        self.draw_score_card(score_card, (0, 235, 198), False)

        settings_size = 38 if compact else 46
        self.settings_button_rect = pygame.Rect(
            best_card.x - settings_size - (12 if compact else 14),
            best_card.centery - settings_size // 2,
            settings_size,
            settings_size,
        )
        self.draw_settings_button()

        best_label = self.small_font.render("BEST", True, (225, 238, 255))
        best_value = self.font.render(f"{self.best_score:03d}", True, (229, 239, 255))
        self.screen.blit(best_label, (best_card.x + label_x_offset, best_card.y + (10 if compact else 13)))
        self.screen.blit(best_value, (best_card.right - best_value.get_width() - 14, best_card.y + value_y_offset))

        score_label = self.small_font.render("CURRENT SCORE", True, (225, 238, 255))
        score_value = self.font.render(f"{self.score:03d}", True, (48, 255, 193))
        score_label_x = score_card.x + (43 if compact else 72)
        self.screen.blit(score_label, (score_label_x, score_card.y + (10 if compact else 13)))
        self.screen.blit(
            score_value,
            (score_card.right - score_value.get_width() - 14, score_card.y + value_y_offset),
        )

        if compact:
            self.draw_trophy((best_card.x + 24, icon_center_y), 0.62)
            self.draw_bars((score_card.x + 24, icon_center_y), 0.62)
        else:
            self.draw_trophy((best_card.x + 45, icon_center_y), 1)
            self.draw_bars((score_card.x + 38, icon_center_y), 1)

        frame = self.board_rect.inflate(48, 36)
        pygame.draw.rect(self.screen, (4, 8, 19), frame.move(0, 8), border_radius=20)
        pygame.draw.rect(self.screen, (0, 39, 54), frame, border_radius=27)
        pygame.draw.rect(self.screen, (0, 210, 235), frame, 2, border_radius=27)

        self.screen.blit(self.board_background, self.board_rect.topleft)
        self.screen.blit(self.board_grid, self.board_rect.topleft)
        self.snake.draw(self.board_rect.topleft)
        self.apple.draw(self.board_rect.topleft)

        footer_y = self.screen.get_height() - 46
        pygame.draw.line(
            self.screen,
            (0, 82, 112),
            (SIDE_PADDING, footer_y),
            (self.screen.get_width() - SIDE_PADDING, footer_y),
        )
        student_label = self.name_font.render(f"Name: {STUDENT_NAME}", True, (135, 255, 232))
        student_label_rect = student_label.get_rect(
            center=(self.screen.get_width() // 2, self.screen.get_height() - 24)
        )
        name_badge = student_label_rect.inflate(32, 14)
        pygame.draw.rect(self.screen, (2, 20, 36), name_badge, border_radius=13)
        pygame.draw.rect(self.screen, (0, 190, 218), name_badge, 1, border_radius=13)
        self.screen.blit(student_label, student_label_rect)
        self.draw_border()

    def draw_score_card(self, rect, accent, is_best):
        pygame.draw.rect(self.screen, (0, 30, 48), rect.inflate(4, 4), border_radius=18)
        pygame.draw.rect(self.screen, (2, 13, 30), rect, border_radius=16)
        pygame.draw.rect(self.screen, accent, rect, 1, border_radius=16)
        highlight = pygame.Rect(rect.x + 12, rect.y + 2, rect.width - 24, 1)
        pygame.draw.line(self.screen, tuple(min(255, channel + 30) for channel in accent), highlight.topleft, highlight.topright)

    def draw_trophy(self, center, scale):
        x, y = center
        gold = (255, 194, 44)
        pygame.draw.rect(self.screen, gold, (x - 11 * scale, y - 15 * scale, 22 * scale, 17 * scale), border_radius=4)
        pygame.draw.rect(self.screen, (255, 222, 91), (x - 7 * scale, y - 11 * scale, 14 * scale, 10 * scale), border_radius=3)
        pygame.draw.arc(self.screen, gold, (x - 18 * scale, y - 14 * scale, 14 * scale, 17 * scale), math.pi / 2, math.pi * 1.5, max(1, round(3 * scale)))
        pygame.draw.arc(self.screen, gold, (x + 4 * scale, y - 14 * scale, 14 * scale, 17 * scale), -math.pi / 2, math.pi / 2, max(1, round(3 * scale)))
        pygame.draw.rect(self.screen, gold, (x - 3 * scale, y + 2 * scale, 6 * scale, 8 * scale))
        pygame.draw.rect(self.screen, gold, (x - 10 * scale, y + 9 * scale, 20 * scale, 4 * scale), border_radius=2)

    def draw_bars(self, center, scale):
        x, y = center
        color = (0, 242, 197)
        widths = (6, 6, 6)
        heights = (12, 21, 30)
        for index, (bar_width, bar_height) in enumerate(zip(widths, heights)):
            left = x + (index * 9 - 10) * scale
            top = y + (13 - bar_height) * scale
            pygame.draw.rect(
                self.screen,
                color,
                (left, top, bar_width * scale, bar_height * scale),
                border_radius=max(1, round(2 * scale)),
            )

    def draw_settings_button(self):
        rect = self.settings_button_rect
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        accent = (0, 238, 255) if hovered or self.settings_open else (0, 176, 213)
        pygame.draw.rect(self.screen, (0, 32, 50), rect.inflate(4, 4), border_radius=14)
        pygame.draw.rect(self.screen, (3, 17, 34), rect, border_radius=12)
        pygame.draw.rect(self.screen, accent, rect, 2, border_radius=12)

        center = rect.center
        for angle in range(0, 360, 45):
            radians = math.radians(angle)
            inner = (center[0] + round(math.cos(radians) * 9), center[1] + round(math.sin(radians) * 9))
            outer = (center[0] + round(math.cos(radians) * 15), center[1] + round(math.sin(radians) * 15))
            pygame.draw.line(self.screen, (143, 249, 255), inner, outer, 4)
        pygame.draw.circle(self.screen, (143, 249, 255), center, 10)
        pygame.draw.circle(self.screen, (3, 17, 34), center, 4)

    def draw_settings_panel(self):
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((1, 7, 18, 210))
        self.screen.blit(shade, (0, 0))

        card = pygame.Rect(0, 0, min(560, self.screen.get_width() - 40), min(390, self.screen.get_height() - 40))
        card.center = self.screen.get_rect().center
        pygame.draw.rect(self.screen, (0, 26, 43), card.inflate(12, 12), border_radius=27)
        pygame.draw.rect(self.screen, (4, 15, 31), card, border_radius=22)
        pygame.draw.rect(self.screen, (0, 202, 230), card, 2, border_radius=22)

        title = self.font.render("SETTINGS", True, (237, 248, 255))
        subtitle = self.small_font.render("MAKE THE ARCADE YOURS", True, (121, 160, 185))
        self.screen.blit(title, (card.x + 28, card.y + 21))
        self.screen.blit(subtitle, (card.x + 29, card.y + 54))

        self.settings_close_rect = pygame.Rect(card.right - 49, card.y + 19, 30, 30)
        pygame.draw.rect(self.screen, (13, 39, 57), self.settings_close_rect, border_radius=9)
        pygame.draw.line(
            self.screen,
            (180, 214, 231),
            (self.settings_close_rect.left + 9, self.settings_close_rect.top + 9),
            (self.settings_close_rect.right - 9, self.settings_close_rect.bottom - 9),
            2,
        )
        pygame.draw.line(
            self.screen,
            (180, 214, 231),
            (self.settings_close_rect.right - 9, self.settings_close_rect.top + 9),
            (self.settings_close_rect.left + 9, self.settings_close_rect.bottom - 9),
            2,
        )

        color_heading = self.small_font.render("SNAKE COLOR", True, (161, 197, 216))
        self.screen.blit(color_heading, (card.x + 29, card.y + 96))
        names = tuple(SNAKE_PALETTES)
        gap = 9
        button_width = (card.width - 58 - gap * (len(names) - 1)) // len(names)
        button_height = 91
        button_y = card.y + 119
        self.color_button_rects = {}

        for index, name in enumerate(names):
            button = pygame.Rect(card.x + 29 + index * (button_width + gap), button_y, button_width, button_height)
            self.color_button_rects[name] = button
            selected = name == self.snake_palette
            palette = SNAKE_PALETTES[name]
            pygame.draw.rect(self.screen, (8, 29, 46), button, border_radius=13)
            pygame.draw.rect(
                self.screen,
                palette[3] if selected else (29, 58, 76),
                button,
                2 if selected else 1,
                border_radius=13,
            )

            swatch_x = button.centerx - 16
            swatch_y = button.y + 18
            pygame.draw.rect(self.screen, palette[0], (swatch_x, swatch_y + 5, 28, 19), border_radius=7)
            pygame.draw.rect(self.screen, palette[2], (swatch_x + 12, swatch_y, 23, 23), border_radius=8)
            pygame.draw.circle(self.screen, (239, 251, 255), (swatch_x + 29, swatch_y + 8), 2)

            name_text = self.small_font.render(name.upper(), True, (232, 243, 250) if selected else (143, 168, 184))
            self.screen.blit(name_text, name_text.get_rect(center=(button.centerx, button.bottom - 16)))

        sound_heading = self.small_font.render("AUDIO", True, (161, 197, 216))
        self.screen.blit(sound_heading, (card.x + 29, card.y + 227))
        sound_row = pygame.Rect(card.x + 29, card.y + 248, card.width - 58, 58)
        pygame.draw.rect(self.screen, (8, 29, 46), sound_row, border_radius=13)
        pygame.draw.rect(self.screen, (29, 58, 76), sound_row, 1, border_radius=13)

        sound_title = self.small_font.render("SOUND & MUSIC", True, (233, 244, 251))
        sound_description = self.small_font.render(
            "Effects and background music" if self.audio_available else "No audio device detected",
            True,
            (125, 157, 177),
        )
        self.screen.blit(sound_title, (sound_row.x + 14, sound_row.y + 9))
        self.screen.blit(sound_description, (sound_row.x + 14, sound_row.y + 31))

        self.sound_button_rect = pygame.Rect(sound_row.right - 102, sound_row.y + 12, 88, 34)
        if not self.audio_available:
            button_color = (43, 52, 65)
            button_label = "N/A"
            label_color = (157, 173, 186)
        elif self.sound_enabled:
            button_color = (0, 125, 107)
            button_label = "ON"
            label_color = (213, 255, 244)
        else:
            button_color = (70, 47, 60)
            button_label = "OFF"
            label_color = (255, 211, 221)
        pygame.draw.rect(self.screen, button_color, self.sound_button_rect, border_radius=11)
        sound_state = self.small_font.render(button_label, True, label_color)
        self.screen.blit(sound_state, sound_state.get_rect(center=self.sound_button_rect.center))

        hint = self.small_font.render("PRESS  S  OR  ESC  TO CLOSE", True, (104, 139, 158))
        self.screen.blit(hint, hint.get_rect(center=(card.centerx, card.bottom - 19)))

    def draw_countdown(self, seconds):
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((1, 7, 18, 115))
        self.screen.blit(shade, (0, 0))

        center = self.board_rect.center
        panel = pygame.Rect(0, 0, 220, 205)
        panel.center = center
        pygame.draw.rect(self.screen, (3, 18, 34), panel, border_radius=24)
        pygame.draw.rect(self.screen, (0, 195, 224), panel, 2, border_radius=24)
        label = self.small_font.render("GET READY", True, (135, 205, 222))
        number = self.game_over_font.render(str(seconds), True, (99, 255, 224))
        hint = self.small_font.render("GAME RESUMES IN", True, (135, 166, 188))
        self.screen.blit(label, label.get_rect(center=(center[0], center[1] - 57)))
        self.screen.blit(number, number.get_rect(center=(center[0], center[1] - 2)))
        self.screen.blit(hint, hint.get_rect(center=(center[0], center[1] + 55)))

    def handle_settings_click(self, position):
        if self.settings_close_rect.collidepoint(position):
            self.settings_open = False
            return

        for name, rect in self.color_button_rects.items():
            if rect.collidepoint(position):
                self.snake_palette = name
                self.snake.palette = SNAKE_PALETTES[name]
                return

        if self.sound_button_rect.collidepoint(position):
            self.toggle_sound()

    def show_game_over(self):
        self.game_over = True
        if self.audio_available and self.sound_enabled:
            pygame.mixer.music.pause()
        self.draw_game_over()

    def draw_game_over(self):
        self.draw_scene()
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((3, 7, 17, 175))
        self.screen.blit(shade, (0, 0))

        card = pygame.Rect(0, 0, min(470, self.screen.get_width() - 64), 270)
        card.center = self.screen.get_rect().center
        pygame.draw.rect(self.screen, (12, 21, 39), card, border_radius=22)
        pygame.draw.rect(self.screen, (60, 86, 119), card, 1, border_radius=22)

        label = self.small_font.render("RUN COMPLETE", True, (89, 234, 205))
        title = self.game_over_font.render("Game over", True, (239, 246, 255))
        score = self.font.render(f"FINAL SCORE  {self.score:03d}", True, (126, 179, 214))
        self.screen.blit(label, label.get_rect(center=(card.centerx, card.y + 48)))
        self.screen.blit(title, title.get_rect(center=(card.centerx, card.y + 99)))
        self.screen.blit(score, score.get_rect(center=(card.centerx, card.y + 149)))

        restart = pygame.Rect(card.x + 28, card.bottom - 65, card.width // 2 - 34, 40)
        quit_button = pygame.Rect(restart.right + 12, restart.y, card.right - restart.right - 40, 40)
        pygame.draw.rect(self.screen, (25, 124, 112), restart, border_radius=11)
        pygame.draw.rect(self.screen, (39, 55, 79), quit_button, border_radius=11)
        restart_text = self.small_font.render("ENTER  PLAY AGAIN", True, (231, 255, 249))
        quit_text = self.small_font.render("ESC  QUIT", True, (195, 209, 229))
        self.screen.blit(restart_text, restart_text.get_rect(center=restart.center))
        self.screen.blit(quit_text, quit_text.get_rect(center=quit_button.center))
        self.draw_border()
        if self.settings_open:
            self.draw_settings_panel()
        pygame.display.flip()

    def draw_border(self):
        rect = self.board_rect.inflate(48, 36)
        pulse = (math.sin(pygame.time.get_ticks() / 460) + 1) / 2
        self.border_glow.fill((0, 0, 0, 0))
        for width, alpha in ((24, 10), (16, 18), (9, 32)):
            pygame.draw.rect(
                self.border_glow,
                (0, 220, 255, round(alpha * (0.65 + pulse * 0.7))),
                rect,
                width,
                border_radius=27,
            )
        self.screen.blit(self.border_glow, (0, 0))
        pygame.draw.rect(
            self.screen,
            (0, round(165 + pulse * 55), 255),
            rect,
            7,
            border_radius=27,
        )
        inner_rect = rect.inflate(-8, -8)
        pygame.draw.rect(self.screen, (102, 248, 255), inner_rect, 1, border_radius=23)

    def run(self):
        running = True
        paused = False                   # True while the game-over screen shows
        move_interval = 1000 / FPS
        next_move = pygame.time.get_ticks()
        keys = {K_LEFT: "left", K_RIGHT: "right", K_UP: "up", K_DOWN: "down"}

        while running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.resize(event.w, event.h)
                elif event.type == MOUSEBUTTONDOWN and event.button == 1:
                    if self.settings_open:
                        was_open = self.settings_open
                        self.handle_settings_click(event.pos)
                        if was_open and not self.settings_open and not paused:
                            self.start_resume_countdown()
                            next_move = pygame.time.get_ticks() + move_interval
                    elif self.settings_button_rect.collidepoint(event.pos):
                        self.settings_open = True
                        self.countdown_until = None
                        next_move = pygame.time.get_ticks() + move_interval
                elif event.type == KEYDOWN:
                    if self.settings_open:
                        if event.key in (K_ESCAPE, K_s):
                            self.settings_open = False
                            if not paused:
                                self.start_resume_countdown()
                            next_move = pygame.time.get_ticks() + move_interval
                        continue
                    elif event.key == K_s:
                        self.settings_open = True
                        self.countdown_until = None
                        next_move = pygame.time.get_ticks() + move_interval
                    elif event.key == K_ESCAPE:
                        running = False
                    elif event.key == K_RETURN and paused:
                        if self.audio_available and self.sound_enabled:
                            pygame.mixer.music.unpause()
                        self.reset()
                        paused = False
                        next_move = pygame.time.get_ticks() + move_interval
                    elif not paused and self.countdown_until is None and event.key in keys:
                        self.snake.set_direction(keys[event.key])

            now = pygame.time.get_ticks()
            was_counting_down = self.countdown_until is not None
            countdown = self.countdown_value(now)
            if was_counting_down and countdown is None:
                next_move = now + move_interval

            if not paused and not self.settings_open and countdown is None and now >= next_move:
                try:
                    self.update()
                except GameOver:
                    self.show_game_over()
                    paused = True
                next_move = now + move_interval

            if paused:
                self.draw_game_over()
            else:
                self.draw(countdown)

            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
