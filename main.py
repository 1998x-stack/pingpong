"""Local two-player Pong. Sound is optional and contact events are debounced."""
from pathlib import Path
import pygame

from game import Game
from settings import WIDTH, HEIGHT, TARGET_FPS

ASSETS = Path(__file__).resolve().parent / "assets"


def optional_sound(name):
    if pygame.mixer.get_init() is None:
        return None
    try:
        return pygame.mixer.Sound(str(ASSETS / name))
    except (pygame.error, OSError):
        return None


def main(max_frames=None):
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Double Ping Pong · W/S & ↑/↓ · R restart")
    background = pygame.image.load(str(ASSETS / "background.png")).convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
    hit_sound = optional_sound("hit.wav")
    restart_sound = optional_sound("restart.wav")
    if pygame.mixer.get_init() is not None:
        try:
            pygame.mixer.music.load(str(ASSETS / "background.mp3"))
            pygame.mixer.music.play(-1)
        except (pygame.error, OSError):
            pass

    game = Game()
    clock = pygame.time.Clock()
    frames = 0
    running = True
    try:
        while running:
            dt = clock.tick(TARGET_FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_q, pygame.K_ESCAPE):
                        running = False
                    elif event.key == pygame.K_r:
                        if restart_sound:
                            restart_sound.play()
                        game = Game()
            if not running:
                break
            game.update(dt)
            if game.handle_collisions() and hit_sound:
                hit_sound.play()
            screen.blit(background, (0, 0))
            game.draw(screen)
            pygame.display.flip()
            frames += 1
            if max_frames is not None and frames >= max_frames:
                break
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
