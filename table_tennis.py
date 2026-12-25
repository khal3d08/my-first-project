"""Table Tennis: you (left) against the computer (right).

Install:  pip install pygame
Run:      python table_tennis.py
Controls: W/S or Up/Down to move, Space to serve or restart, Esc to quit.
"""
import random
import sys

import pygame

WIDTH, HEIGHT = 900, 540
FPS = 60
PADDLE_W, PADDLE_H, BALL_SIZE = 14, 90, 14
PLAYER_SPEED, CPU_SPEED = 420, 330  # pixels per second
SERVE_SPEED, MAX_SPEED = 380, 800
WINNING_SCORE = 11

TABLE_BLUE = (18, 80, 140)
WHITE = (245, 245, 245)
RED = (210, 50, 50)
BLACK = (30, 30, 30)
ORANGE = (255, 165, 40)


def server_for(player, cpu):
    """Serve swaps every 2 points, then every point from 10-10."""
    total = player + cpu
    if player >= 10 and cpu >= 10:
        turns = total
    else:
        turns = total // 2
    return "player" if turns % 2 == 0 else "cpu"


def winner(player, cpu):
    """A game goes to 11 and must be won by 2 points."""
    if max(player, cpu) >= WINNING_SCORE and abs(player - cpu) >= 2:
        return "You win!" if player > cpu else "Computer wins!"
    return None


class Game:
    def __init__(self):
        self.player = pygame.Rect(30, 0, PADDLE_W, PADDLE_H)
        self.cpu = pygame.Rect(WIDTH - 30 - PADDLE_W, 0, PADDLE_W, PADDLE_H)
        self.reset()

    def reset(self):
        self.scores = [0, 0]  # player, computer
        self.player.centery = self.cpu.centery = HEIGHT // 2
        self.player_y = float(self.player.y)
        self.cpu_y = float(self.cpu.y)
        self.new_rally()

    def new_rally(self):
        self.in_play = False
        self.x, self.y = WIDTH / 2, HEIGHT / 2
        self.vx = self.vy = 0.0
        self.cpu_aim = 0

    def serve(self):
        direction = 1 if server_for(*self.scores) == "player" else -1
        self.vx = SERVE_SPEED * direction
        self.vy = random.uniform(-180, 180)
        self.cpu_aim = random.randint(-40, 40)
        self.in_play = True

    def move_paddles(self, keys, dt):
        move = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (
            keys[pygame.K_w] or keys[pygame.K_UP])
        self.player_y += move * PLAYER_SPEED * dt

        # The computer follows the ball, slightly off-centre so it can miss.
        target = self.y + self.cpu_aim if self.vx > 0 else HEIGHT / 2
        gap = target - (self.cpu_y + PADDLE_H / 2)
        step = CPU_SPEED * dt
        self.cpu_y += max(-step, min(step, gap))

        self.player_y = max(0, min(HEIGHT - PADDLE_H, self.player_y))
        self.cpu_y = max(0, min(HEIGHT - PADDLE_H, self.cpu_y))
        self.player.y, self.cpu.y = round(self.player_y), round(self.cpu_y)

    def ball_rect(self):
        rect = pygame.Rect(0, 0, BALL_SIZE, BALL_SIZE)
        rect.center = (round(self.x), round(self.y))
        return rect

    def bounce(self, paddle, direction):
        # Hitting nearer the edge of the bat gives a sharper angle.
        offset = (self.y - paddle.centery) / (PADDLE_H / 2)
        offset = max(-1, min(1, offset))
        speed = min(abs(self.vx) * 1.06, MAX_SPEED)
        self.vx = speed * direction
        self.vy = offset * 380
        if direction == 1:
            self.x = paddle.right + BALL_SIZE / 2
        else:
            self.x = paddle.left - BALL_SIZE / 2
        self.cpu_aim = random.randint(-60, 60)

    def update(self, keys, dt):
        if winner(*self.scores):
            return
        self.move_paddles(keys, dt)
        if not self.in_play:
            return

        self.x += self.vx * dt
        self.y += self.vy * dt

        half = BALL_SIZE / 2
        if self.y < half:
            self.y, self.vy = half, abs(self.vy)
        elif self.y > HEIGHT - half:
            self.y, self.vy = HEIGHT - half, -abs(self.vy)

        ball = self.ball_rect()
        if self.vx < 0 and ball.colliderect(self.player):
            self.bounce(self.player, 1)
        elif self.vx > 0 and ball.colliderect(self.cpu):
            self.bounce(self.cpu, -1)

        if self.x < 0:
            self.scores[1] += 1
            self.new_rally()
        elif self.x > WIDTH:
            self.scores[0] += 1
            self.new_rally()

    def draw(self, screen, big, small):
        screen.fill(TABLE_BLUE)
        pygame.draw.rect(screen, WHITE, (0, 0, WIDTH, HEIGHT), 4)
        pygame.draw.line(screen, WHITE, (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 1)
        pygame.draw.line(screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 6)
        pygame.draw.rect(screen, RED, self.player, border_radius=6)
        pygame.draw.rect(screen, BLACK, self.cpu, border_radius=6)
        pygame.draw.circle(screen, ORANGE, self.ball_rect().center, BALL_SIZE // 2)

        def text(message, font, centre):
            image = font.render(message, True, WHITE)
            screen.blit(image, image.get_rect(center=centre))

        text(str(self.scores[0]), big, (WIDTH // 4, 50))
        text(str(self.scores[1]), big, (3 * WIDTH // 4, 50))

        result = winner(*self.scores)
        if result:
            text(result, big, (WIDTH // 2, HEIGHT // 2 - 60))
            text("Press Space to play again", small, (WIDTH // 2, HEIGHT - 40))
        elif not self.in_play:
            who = "Your" if server_for(*self.scores) == "player" else "Computer's"
            text(f"{who} serve - press Space", small, (WIDTH // 2, HEIGHT - 40))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Table Tennis")
    clock = pygame.time.Clock()
    big = pygame.font.Font(None, 72)
    small = pygame.font.Font(None, 32)
    game = Game()

    while True:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if winner(*game.scores):
                    game.reset()
                elif not game.in_play:
                    game.serve()

        game.update(pygame.key.get_pressed(), dt)
        game.draw(screen, big, small)
        pygame.display.flip()


if __name__ == "__main__":
    main()
