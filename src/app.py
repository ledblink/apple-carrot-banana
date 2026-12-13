import json
import pygame

from src.settings import (
    DEBUG,
    BASE_WIDTH,
    BASE_HEIGHT,
    TARGET_FPS,
    DEFAULT_LANGUAGE,
    CONFIG_PATH
)
from src.localization import Localization


class App:
    def __init__(self):
        pygame.init()

        self.config = self.load_config()
        self.localization = Localization(DEFAULT_LANGUAGE)

        configured_language = self.config.get("language", DEFAULT_LANGUAGE)

        if configured_language in self.localization.translations:
            self.localization.set_language(configured_language)
        else:
            print(f"[App] Invalid language '{configured_language}'. Using '{DEFAULT_LANGUAGE}'.")
            self.config["language"] = DEFAULT_LANGUAGE

        self.display_mode = self.config["display_mode"]
        self.window_size = tuple(self.config["window_size"])

        self.screen = None
        self.set_display_mode()

        pygame.display.set_caption(self.localization.get("game.title"))

        self.clock = pygame.time.Clock()
        self.running = True

        self.warning_active = True
        self.warning_start = pygame.time.get_ticks()

        self.warning_fade_in = 2000
        self.warning_hold = 4000
        self.warning_fade_out = 2000

        self.warning_total_duration = (
            self.warning_fade_in
            + self.warning_hold
            + self.warning_fade_out
        )

        self.info_active = False
        self.info_start = 0

        self.info_fade_in = 1500
        self.info_hold = 4000
        self.info_fade_out = 1500

        self.info_total_duration = (
            self.info_fade_in
            + self.info_hold
            + self.info_fade_out
        )

        self.info_font = pygame.font.SysFont("Arial", 14)

        if DEBUG:
            print("[App] Debug mode enabled.")
            print(f"[App] Resolution: {BASE_WIDTH}x{BASE_HEIGHT}")
            print(f"[App] Target FPS: {TARGET_FPS}")
            print(f"[App] Display mode: {self.display_mode}")
            print(f"[App] Language: {self.localization.current_language}")

    def load_config(self):
        defaults = {
            "display_mode": "fullscreen",
            "window_size": [960, 540],
            "language": DEFAULT_LANGUAGE
        }

        if not CONFIG_PATH.exists():
            self.save_config(defaults)
            return defaults

        try:
            with CONFIG_PATH.open("r", encoding="utf-8") as f:
                config = json.load(f)

            if not isinstance(config, dict):
                raise ValueError("Configuration must be a JSON object.")

            for key, value in defaults.items():
                if key not in config:
                    config[key] = value

            if config["display_mode"] not in ("fullscreen", "windowed"):
                print("[App] Invalid display mode. Using fullscreen.")
                config["display_mode"] = "fullscreen"

            try:
                width, height = config["window_size"]

                if (
                    not isinstance(width, int)
                    or not isinstance(height, int)
                    or width < 320
                    or height < 180
                ):
                    raise ValueError()

            except (TypeError, ValueError):
                print("[App] Invalid window size. Using 960x540.")
                config["window_size"] = [960, 540]

            return config

        except (OSError, json.JSONDecodeError, ValueError) as error:
            print(f"[App] Failed to load config.json: {error}")
            return defaults

    def save_config(self, config=None):
        if config is None:
            config = self.config

        try:
            with CONFIG_PATH.open("w", encoding="utf-8") as f:
                json.dump(config, f, indent=4, ensure_ascii=False)

        except OSError as error:
            print(f"[App] Failed to save config.json: {error}")

    def set_display_mode(self):
        if self.display_mode == "fullscreen":
            info = pygame.display.Info()
            size = (info.current_w, info.current_h)

            self.screen = pygame.display.set_mode(size, pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(
                self.window_size,
                pygame.RESIZABLE
            )

        if DEBUG:
            print(f"[App] Display mode set to: {self.display_mode}")

    def toggle_fullscreen(self):
        if self.display_mode == "windowed":
            self.window_size = self.screen.get_size()
            self.display_mode = "fullscreen"
        else:
            self.display_mode = "windowed"

        self.set_display_mode()

        self.config["display_mode"] = self.display_mode
        self.config["window_size"] = list(self.window_size)
        self.save_config()

    def resize_window(self, size):
        if self.display_mode != "windowed":
            return

        width = max(320, size[0])
        height = max(180, size[1])

        self.window_size = (width, height)

        self.screen = pygame.display.set_mode(
            self.window_size,
            pygame.RESIZABLE
        )

        if DEBUG:
            print(f"[App] Window resized: {width}x{height}")

    def change_language(self, language):
        if self.localization.set_language(language):
            self.config["language"] = language
            pygame.display.set_caption(self.localization.get("game.title"))
            self.save_config()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(TARGET_FPS)

        self.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.VIDEORESIZE:
                self.resize_window(event.size)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                elif event.key == pygame.K_F11:
                    self.toggle_fullscreen()

                elif event.key == pygame.K_1:
                    self.change_language("en")

                elif event.key == pygame.K_2:
                    self.change_language("pl")

    def update(self):
        current_time = pygame.time.get_ticks()

        if self.warning_active:
            elapsed = current_time - self.warning_start

            if elapsed >= self.warning_total_duration:
                self.warning_active = False
                self.info_active = True
                self.info_start = current_time

        elif self.info_active:
            elapsed = current_time - self.info_start

            if elapsed >= self.info_total_duration:
                self.info_active = False

    def get_fade_alpha(self, elapsed, fade_in, hold, fade_out):
        if elapsed < fade_in:
            return int((elapsed / fade_in) * 255)

        if elapsed < fade_in + hold:
            return 255

        fade_out_elapsed = elapsed - fade_in - hold

        return max(
            0,
            int(255 * (1 - fade_out_elapsed / fade_out))
        )

    def draw_warning(self):
        self.screen.fill((0, 0, 0))

        elapsed = pygame.time.get_ticks() - self.warning_start

        alpha = self.get_fade_alpha(
            elapsed,
            self.warning_fade_in,
            self.warning_hold,
            self.warning_fade_out
        )

        screen_width, screen_height = self.screen.get_size()

        scale = min(
            screen_width / BASE_WIDTH,
            screen_height / BASE_HEIGHT
        )

        offset_y = (screen_height - BASE_HEIGHT * scale) / 2

        title_font = pygame.font.SysFont(
            "Arial",
            max(1, int(48 * scale)),
            bold=True
        )

        message_font = pygame.font.SysFont(
            "Arial",
            max(1, int(15 * scale))
        )

        title = title_font.render(
            self.localization.get("warning.title"),
            True,
            (255, 255, 255)
        )
        title.set_alpha(alpha)

        title_rect = title.get_rect(
            center=(
                screen_width // 2,
                int(offset_y + 105 * scale)
            )
        )

        self.screen.blit(title, title_rect)

        message = self.localization.get("warning.message")
        words = message.split()

        lines = []
        current_line = ""

        max_width = int(560 * scale)

        for word in words:
            test_line = f"{current_line} {word}".strip()

            if message_font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)

                current_line = word

        if current_line:
            lines.append(current_line)

        message_y = int(offset_y + 165 * scale)

        for line in lines:
            surface = message_font.render(
                line,
                True,
                (210, 210, 210)
            )

            surface.set_alpha(alpha)

            rect = surface.get_rect(
                center=(screen_width // 2, message_y)
            )

            self.screen.blit(surface, rect)
            message_y += int(21 * scale)

    def draw_info(self):
        self.screen.fill((0, 0, 0))

        elapsed = pygame.time.get_ticks() - self.info_start

        alpha = self.get_fade_alpha(
            elapsed,
            self.info_fade_in,
            self.info_hold,
            self.info_fade_out
        )

        message = self.localization.get("info.open_source")

        screen_width, screen_height = self.screen.get_size()

        scale = min(
            screen_width / BASE_WIDTH,
            screen_height / BASE_HEIGHT
        )

        font = pygame.font.SysFont(
            "Arial",
            max(1, int(14 * scale))
        )

        surface = font.render(
            message,
            True,
            (170, 170, 170)
        )

        surface.set_alpha(alpha)

        rect = surface.get_rect(
            center=(screen_width // 2, screen_height // 2)
        )

        self.screen.blit(surface, rect)

    def render(self):
        self.screen.fill((0, 0, 0))

        if self.warning_active:
            self.draw_warning()
        elif self.info_active:
            self.draw_info()

        pygame.display.flip()

    def quit(self):
        if self.display_mode == "windowed":
            self.window_size = self.screen.get_size()

        self.config["display_mode"] = self.display_mode
        self.config["window_size"] = list(self.window_size)
        self.save_config()

        pygame.quit()
