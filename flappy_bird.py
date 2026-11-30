import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen Dimensions & Constants
WIDTH, HEIGHT = 420, 650
FPS = 60
GRAVITY = 0.45
JUMP_STRENGTH = -8.5
PIPE_SPEED = 3.5
PIPE_GAP = 160
PIPE_FREQUENCY = 1500  # milliseconds

# Colors (Modern Flat Palette)
SKY_BLUE = (113, 197, 207)
CLOUD_WHITE = (240, 248, 255)
GROUND_TAN = (222, 216, 149)
GRASS_GREEN = (115, 191, 46)
PIPE_GREEN = (85, 166, 48)
PIPE_DARK = (56, 118, 29)
BIRD_YELLOW = (255, 209, 102)
BIRD_ORANGE = (247, 127, 0)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)

# Setup Screen & Clock
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird - Python Edition")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Segoe UI", 42, bold=True)
font_medium = pygame.font.SysFont("Segoe UI", 24, bold=True)
font_small = pygame.font.SysFont("Segoe UI", 18)


class Bird:
    def __init__(self):
        self.x = 90
        self.y = HEIGHT // 2
        self.radius = 17
        self.velocity = 0

    def flap(self):
        self.velocity = JUMP_STRENGTH

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity

    def draw(self, surface):
        # Bird Body
        pygame.draw.circle(surface, BIRD_YELLOW, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y)), self.radius, 2)
        # Eye
        pygame.draw.circle(surface, WHITE, (int(self.x + 7), int(self.y - 5)), 5)
        pygame.draw.circle(surface, BLACK, (int(self.x + 8), int(self.y - 5)), 2)
        # Beak
        beak = [
            (self.x + self.radius - 2, self.y - 2),
            (self.x + self.radius + 10, self.y + 2),
            (self.x + self.radius - 2, self.y + 6),
        ]
        pygame.draw.polygon(surface, BIRD_ORANGE, beak)
        pygame.draw.polygon(surface, BLACK, beak, 1)

    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius + 3,
            self.y - self.radius + 3,
            (self.radius - 3) * 2,
            (self.radius - 3) * 2,
        )


class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 65
        self.gap_y = random.randint(140, HEIGHT - 220)
        self.passed = False

        self.top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y - PIPE_GAP // 2)
        self.bottom_rect = pygame.Rect(
            self.x,
            self.gap_y + PIPE_GAP // 2,
            self.width,
            HEIGHT - (self.gap_y + PIPE_GAP // 2) - 70,
        )

    def update(self):
        self.x -= PIPE_SPEED
        self.top_rect.x = int(self.x)
        self.bottom_rect.x = int(self.x)

    def draw(self, surface):
        # Top Pipe
        pygame.draw.rect(surface, PIPE_GREEN, self.top_rect)
        pygame.draw.rect(surface, PIPE_DARK, self.top_rect, 3)
        top_cap = pygame.Rect(self.top_rect.x - 4, self.top_rect.bottom - 22, self.width + 8, 22)
        pygame.draw.rect(surface, PIPE_GREEN, top_cap)
        pygame.draw.rect(surface, PIPE_DARK, top_cap, 3)

        # Bottom Pipe
        pygame.draw.rect(surface, PIPE_GREEN, self.bottom_rect)
        pygame.draw.rect(surface, PIPE_DARK, self.bottom_rect, 3)
        bottom_cap = pygame.Rect(self.bottom_rect.x - 4, self.bottom_rect.top, self.width + 8, 22)
        pygame.draw.rect(surface, PIPE_GREEN, bottom_cap)
        pygame.draw.rect(surface, PIPE_DARK, bottom_cap, 3)


def draw_background(surface, ground_scroll):
    surface.fill(SKY_BLUE)
    # Decorative Clouds
    for cx, cy in [(70, 110), (260, 170), (350, 90)]:
        pygame.draw.circle(surface, CLOUD_WHITE, (cx, cy), 24)
        pygame.draw.circle(surface, CLOUD_WHITE, (cx + 20, cy + 5), 20)
        pygame.draw.circle(surface, CLOUD_WHITE, (cx - 18, cy + 7), 18)

    # Scrolling Ground
    pygame.draw.rect(surface, GROUND_TAN, (0, HEIGHT - 70, WIDTH, 70))
    pygame.draw.rect(surface, GRASS_GREEN, (0, HEIGHT - 70, WIDTH, 16))
    for i in range(-40, WIDTH + 40, 40):
        pygame.draw.line(
            surface,
            PIPE_DARK,
            (i + ground_scroll, HEIGHT - 70),
            (i + 15 + ground_scroll, HEIGHT - 54),
            3,
        )


def main():
    bird = Bird()
    pipes = []
    score = 0
    high_score = 0
    ground_scroll = 0
    game_active = False
    game_over = False

    SPAWN_PIPE = pygame.USEREVENT
    pygame.time.set_timer(SPAWN_PIPE, PIPE_FREQUENCY)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    if not game_active and not game_over:
                        game_active = True
                        bird.flap()
                    elif game_active:
                        bird.flap()
                    elif game_over:
                        # Reset Game
                        bird = Bird()
                        pipes.clear()
                        score = 0
                        game_over = False
                        game_active = True
                        bird.flap()

            if event.type == SPAWN_PIPE and game_active:
                pipes.append(Pipe(WIDTH + 20))

        # Scroll ground when active or on start screen
        if not game_over:
            ground_scroll = (ground_scroll - PIPE_SPEED) % 40

        draw_background(screen, ground_scroll)

        if game_active:
            bird.update()

            for pipe in pipes[:]:
                pipe.update()
                pipe.draw(screen)

                # Collision Check
                if bird.get_rect().colliderect(pipe.top_rect) or bird.get_rect().colliderect(pipe.bottom_rect):
                    game_active = False
                    game_over = True

                # Score Update
                if not pipe.passed and pipe.x + pipe.width < bird.x:
                    pipe.passed = True
                    score += 1
                    high_score = max(high_score, score)

                # Remove off-screen pipes
                if pipe.x + pipe.width < -20:
                    pipes.remove(pipe)

            # Ground & Ceiling Collision
            if bird.y + bird.radius >= HEIGHT - 70 or bird.y - bird.radius <= 0:
                game_active = False
                game_over = True

        bird.draw(screen)

        # UI Overlays
        if game_active:
            score_text = font_large.render(str(score), True, WHITE)
            shadow_text = font_large.render(str(score), True, BLACK)
            screen.blit(shadow_text, (WIDTH // 2 - score_text.get_width() // 2 + 2, 32))
            screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 30))

        elif not game_over:
            title = font_large.render("FLAPPY BIRD", True, WHITE)
            prompt = font_medium.render("Press SPACE to Start", True, BLACK)
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 160))
            screen.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, 225))

        else:
            # Game Over Card
            card = pygame.Rect(65, 190, WIDTH - 130, 210)
            pygame.draw.rect(screen, WHITE, card, border_radius=12)
            pygame.draw.rect(screen, BLACK, card, 3, border_radius=12)

            over_txt = font_large.render("GAME OVER", True, BIRD_ORANGE)
            sc_txt = font_medium.render(f"Score: {score}", True, BLACK)
            hi_txt = font_medium.render(f"Best: {high_score}", True, PIPE_DARK)
            restart_txt = font_small.render("Press SPACE to Play Again", True, BLACK)

            screen.blit(over_txt, (WIDTH // 2 - over_txt.get_width() // 2, 210))
            screen.blit(sc_txt, (WIDTH // 2 - sc_txt.get_width() // 2, 270))
            screen.blit(hi_txt, (WIDTH // 2 - hi_txt.get_width() // 2, 308))
            screen.blit(restart_txt, (WIDTH // 2 - restart_txt.get_width() // 2, 355))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()