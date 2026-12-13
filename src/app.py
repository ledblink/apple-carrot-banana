import pygame

from src.settings import DEBUG, BASE_WIDTH, BASE_HEIGHT, TARGET_FPS


class App:
    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (BASE_WIDTH, BASE_HEIGHT)
        )

        pygame.display.set_caption("Apple Carrot Banana")

        self.clock = pygame.time.Clock()
        self.running = True

        if DEBUG:
            print("Debug mode enabled.")
            print(f"Resolution: {BASE_WIDTH}x{BASE_HEIGHT}")
            print(f"Target FPS: {TARGET_FPS}")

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

    def update(self):
        pass

    def render(self):
        self.screen.fill((25, 25, 30))
        pygame.display.flip()

    def quit(self):
        pygame.quit()