
import pygame
import sys
import random

from environment import ZombieSurvivalEnv
from agent import QLearningAgent

pygame.init()

# Window settings
WIDTH = 900
HEIGHT = 700
ARENA_SIZE = 600
CELL = 60
HUD_WIDTH = 300

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ZOMBIE SURVIVAL")

clock = pygame.time.Clock()

# Fonts
TITLE_FONT = pygame.font.SysFont("arial", 48, bold=True)
FONT = pygame.font.SysFont("arial", 25, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 18)

# Colors
BLACK = (15, 18, 25)
WHITE = (245, 245, 245)
RED = (220, 55, 55)
GREEN = (45, 200, 100)
YELLOW = (255, 210, 60)
BLUE = (65, 150, 240)
GREY = (90, 95, 105)
DARK_GREEN = (35, 90, 55)
FLOOR = (65, 75, 65)
BROWN = (105, 75, 50)

# Game states
MENU = "menu"
CHARACTER = "character"
DIFFICULTY = "difficulty"
PLAYING = "playing"
GAME_OVER = "game_over"

game_state = MENU
play_mode = None
character = "boy"
difficulty = "medium"

env = None
agent = None

paused = False
ai_timer = 0
AI_DELAY = 350


def draw_text(text, font, color, x, y, center=True):
    surface = font.render(text, True, color)
    rect = surface.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(surface, rect)


def draw_button(text, rect, color):
    pygame.draw.rect(screen, color, rect, border_radius=12)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=12)

    draw_text(
        text,
        FONT,
        WHITE,
        rect.centerx,
        rect.centery
    )


def draw_background():
    screen.fill(BLACK)

    # Arena floor
    pygame.draw.rect(
        screen,
        FLOOR,
        (0, 0, ARENA_SIZE, ARENA_SIZE)
    )

    # Grass-like floor details
    for i in range(0, ARENA_SIZE, 30):
        for j in range(0, ARENA_SIZE, 30):
            pygame.draw.circle(
                screen,
                DARK_GREEN,
                (i + 12, j + 15),
                2
            )

    # Arena border
    pygame.draw.rect(
        screen,
        WHITE,
        (0, 0, ARENA_SIZE, ARENA_SIZE),
        4
    )


def draw_survivor(position):
    x, y = position

    cx = x * CELL + CELL // 2
    cy = y * CELL + CELL // 2

    # Shadow
    pygame.draw.ellipse(
        screen,
        BLACK,
        (cx - 17, cy + 15, 34, 10)
    )

    # Legs
    pygame.draw.line(
        screen, (30, 30, 35),
        (cx - 7, cy + 8),
        (cx - 10, cy + 22), 6
    )

    pygame.draw.line(
        screen, (30, 30, 35),
        (cx + 7, cy + 8),
        (cx + 10, cy + 22), 6
    )

    # Body
    body_color = BLUE if character == "boy" else (220, 90, 160)

    pygame.draw.rect(
        screen,
        body_color,
        (cx - 13, cy - 8, 26, 28),
        border_radius=7
    )

    # Head
    pygame.draw.circle(
        screen,
        (235, 185, 145),
        (cx, cy - 17),
        13
    )

    # Hair
    hair_color = (55, 35, 25) if character == "boy" else (45, 25, 20)

    pygame.draw.arc(
        screen,
        hair_color,
        (cx - 13, cy - 30, 26, 23),
        0,
        3.14,
        5
    )

    if character == "girl":
        pygame.draw.circle(
            screen, hair_color,
            (cx - 13, cy - 12), 6
        )
        pygame.draw.circle(
            screen, hair_color,
            (cx + 13, cy - 12), 6
        )

    # Eyes
    pygame.draw.circle(
        screen, BLACK,
        (cx - 5, cy - 18), 2
    )
    pygame.draw.circle(
        screen, BLACK,
        (cx + 5, cy - 18), 2
    )


def draw_zombie(position):
    x, y = position

    cx = x * CELL + CELL // 2
    cy = y * CELL + CELL // 2

    # Shadow
    pygame.draw.ellipse(
        screen,
        BLACK,
        (cx - 18, cy + 15, 36, 10)
    )

    # Arms
    pygame.draw.line(
        screen, (70, 135, 65),
        (cx - 10, cy),
        (cx - 23, cy + 8), 7
    )

    pygame.draw.line(
        screen, (70, 135, 65),
        (cx + 10, cy),
        (cx + 23, cy + 8), 7
    )

    # Body
    pygame.draw.rect(
        screen,
        (65, 130, 60),
        (cx - 14, cy - 4, 28, 28),
        border_radius=6
    )

    # Head
    pygame.draw.circle(
        screen,
        (105, 175, 85),
        (cx, cy - 15),
        15
    )

    # Eyes
    pygame.draw.circle(
        screen, RED,
        (cx - 6, cy - 17), 4
    )

    pygame.draw.circle(
        screen, RED,
        (cx + 6, cy - 17), 4
    )

    # Mouth
    pygame.draw.line(
        screen, BLACK,
        (cx - 6, cy - 8),
        (cx + 6, cy - 8), 3
    )


def draw_supply(position):
    x, y = position

    cx = x * CELL + CELL // 2
    cy = y * CELL + CELL // 2

    pygame.draw.rect(
        screen,
        RED,
        (cx - 14, cy - 14, 28, 28),
        border_radius=5
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (cx - 3, cy - 10, 6, 20)
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (cx - 10, cy - 3, 20, 6)
    )


def draw_hud():
    pygame.draw.rect(
        screen,
        BLACK,
        (ARENA_SIZE, 0, HUD_WIDTH, HEIGHT)
    )

    draw_text(
        "SURVIVAL STATUS",
        FONT, YELLOW,
        ARENA_SIZE + 150, 45
    )

    draw_text(
        f"Mode: {play_mode.upper()}",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 100,
        False
    )

    draw_text(
        f"Difficulty: {difficulty.upper()}",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 135,
        False
    )

    draw_text(
        f"Survivor: {character.upper()}",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 170,
        False
    )

    draw_text(
        f"Health: {env.health}",
        FONT, GREEN if env.health > 30 else RED,
        ARENA_SIZE + 25, 230,
        False
    )

    # Health bar
    pygame.draw.rect(
        screen,
        GREY,
        (ARENA_SIZE + 25, 270, 240, 20),
        border_radius=8
    )

    pygame.draw.rect(
        screen,
        GREEN if env.health > 30 else RED,
        (ARENA_SIZE + 25, 270, int(240 * env.health / 100), 20),
        border_radius=8
    )

    draw_text(
        f"Steps: {env.steps}",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 325,
        False
    )

    draw_text(
        f"Supplies: {env.supplies_collected}",
        SMALL_FONT, YELLOW,
        ARENA_SIZE + 25, 360,
        False
    )

    draw_text(
        f"Reward: {env.total_reward:.1f}",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 395,
        False
    )

    draw_text(
        f"Zombies: {len(env.zombies)}",
        SMALL_FONT, RED,
        ARENA_SIZE + 25, 430,
        False
    )

    pygame.draw.line(
        screen,
        GREY,
        (ARENA_SIZE + 20, 475),
        (WIDTH - 20, 475),
        2
    )

    draw_text(
        "CONTROLS",
        FONT, YELLOW,
        ARENA_SIZE + 150, 510
    )

    draw_text(
        "W / A / S / D",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 550,
        False
    )

    draw_text(
        "Arrow keys: Move",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 580,
        False
    )

    draw_text(
        "P: Pause    R: Restart",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 615,
        False
    )

    draw_text(
        "ESC: Quit",
        SMALL_FONT, WHITE,
        ARENA_SIZE + 25, 650,
        False
    )


def draw_game():
    draw_background()

    for supply in env.supplies:
        draw_supply(supply)

    for zombie in env.zombies:
        draw_zombie(zombie)

    draw_survivor(env.player)

    draw_hud()


def start_game():
    global env, agent, game_state
    global paused, ai_timer

    env = ZombieSurvivalEnv(difficulty)

    if play_mode == "AI":
        try:
            agent = QLearningAgent()
            agent.load("results/q_table.pkl")
        except Exception as error:
            print("Could not load trained Q-table:", error)
            agent = None

    game_state = PLAYING
    paused = False
    ai_timer = 0


def draw_menu():
    screen.fill((20, 25, 35))

    draw_text(
        "ZOMBIE SURVIVAL",
        TITLE_FONT, GREEN,
        WIDTH // 2, 150
    )

    draw_text(
        "SURVIVE THE ZOMBIE APOCALYPSE",
        FONT, WHITE,
        WIDTH // 2, 215
    )

    draw_button(
        "AI PLAYING",
        pygame.Rect(300, 310, 300, 65),
        (40, 115, 190)
    )

    draw_button(
        "HUMAN PLAYING",
        pygame.Rect(300, 405, 300, 65),
        (165, 75, 130)
    )

    draw_text(
        "Choose how you want to survive!",
        SMALL_FONT, YELLOW,
        WIDTH // 2, 540
    )


def draw_character_selection():
    screen.fill((25, 30, 40))

    draw_text(
        "CHOOSE YOUR SURVIVOR",
        TITLE_FONT, YELLOW,
        WIDTH // 2, 150
    )

    draw_button(
        "BOY",
        pygame.Rect(180, 300, 220, 80),
        BLUE
    )

    draw_button(
        "GIRL",
        pygame.Rect(500, 300, 220, 80),
        (190, 75, 145)
    )

    draw_text(
        "Select your character",
        FONT, WHITE,
        WIDTH // 2, 470
    )


def draw_difficulty_selection():
    screen.fill((25, 30, 40))

    draw_text(
        "SELECT DIFFICULTY",
        TITLE_FONT, YELLOW,
        WIDTH // 2, 150
    )

    draw_button(
        "EASY",
        pygame.Rect(100, 320, 200, 75),
        GREEN
    )

    draw_button(
        "MEDIUM",
        pygame.Rect(350, 320, 200, 75),
        (220, 155, 45)
    )

    draw_button(
        "HARD",
        pygame.Rect(600, 320, 200, 75),
        RED
    )

    draw_text(
        "Easy: Slower zombies",
        SMALL_FONT, WHITE,
        WIDTH // 2, 470
    )

    draw_text(
        "Hard: Faster and stronger zombies",
        SMALL_FONT, WHITE,
        WIDTH // 2, 505
    )


def draw_game_over():
    draw_game()

    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(190)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))

    if env.health <= 0:
        message = "YOU WERE CAUGHT!"
        color = RED
    else:
        message = "YOU SURVIVED!"
        color = GREEN

    draw_text(
        message,
        TITLE_FONT, color,
        WIDTH // 2, 250
    )

    draw_text(
        f"Supplies collected: {env.supplies_collected}",
        FONT, WHITE,
        WIDTH // 2, 330
    )

    draw_text(
        f"Survival steps: {env.steps}",
        FONT, WHITE,
        WIDTH // 2, 375
    )

    draw_text(
        "Press R to play again",
        FONT, YELLOW,
        WIDTH // 2, 465
    )

    draw_text(
        "Press ESC to exit",
        SMALL_FONT, WHITE,
        WIDTH // 2, 510
    )


def move_human(key):
    if key in (pygame.K_UP, pygame.K_w):
        return 0
    if key in (pygame.K_DOWN, pygame.K_s):
        return 1
    if key in (pygame.K_LEFT, pygame.K_a):
        return 2
    if key in (pygame.K_RIGHT, pygame.K_d):
        return 3

    return None


def main():
    global game_state, play_mode, character
    global difficulty, paused, ai_timer

    running = True

    while running:
        clock.tick(60)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    if game_state == MENU:
                        running = False
                    else:
                        game_state = MENU

                elif game_state == PLAYING:

                    if event.key == pygame.K_p:
                        paused = not paused

                    elif event.key == pygame.K_r:
                        start_game()

                    elif play_mode == "HUMAN" and not paused:
                        action = move_human(event.key)

                        if action is not None:
                            _, _, done = env.step(action)

                            if done:
                                game_state = GAME_OVER

                elif game_state == GAME_OVER:
                    if event.key == pygame.K_r:
                        start_game()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                if game_state == MENU:

                    if pygame.Rect(300, 310, 300, 65).collidepoint(mx, my):
                        play_mode = "AI"
                        game_state = CHARACTER

                    elif pygame.Rect(300, 405, 300, 65).collidepoint(mx, my):
                        play_mode = "HUMAN"
                        game_state = CHARACTER

                elif game_state == CHARACTER:

                    if pygame.Rect(180, 300, 220, 80).collidepoint(mx, my):
                        character = "boy"
                        game_state = DIFFICULTY

                    elif pygame.Rect(500, 300, 220, 80).collidepoint(mx, my):
                        character = "girl"
                        game_state = DIFFICULTY

                elif game_state == DIFFICULTY:

                    if pygame.Rect(100, 320, 200, 75).collidepoint(mx, my):
                        difficulty = "easy"
                        start_game()

                    elif pygame.Rect(350, 320, 200, 75).collidepoint(mx, my):
                        difficulty = "medium"
                        start_game()

                    elif pygame.Rect(600, 320, 200, 75).collidepoint(mx, my):
                        difficulty = "hard"
                        start_game()

        if game_state == MENU:
            draw_menu()

        elif game_state == CHARACTER:
            draw_character_selection()

        elif game_state == DIFFICULTY:
            draw_difficulty_selection()

        elif game_state == PLAYING:

            if play_mode == "AI" and not paused:
                ai_timer += clock.get_time()

                if ai_timer >= AI_DELAY:
                    ai_timer = 0

                    if agent is not None:
                        action = agent.choose_action(
                            env.get_state(),
                            training=False
                        )
                    else:
                        action = random.randint(0, 4)

                    _, _, done = env.step(action)

                    if done:
                        game_state = GAME_OVER

            if paused:
                draw_game()
                draw_text(
                    "PAUSED",
                    TITLE_FONT, YELLOW,
                    ARENA_SIZE // 2, ARENA_SIZE // 2
                )
            else:
                draw_game()

        elif game_state == GAME_OVER:
            draw_game_over()

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
