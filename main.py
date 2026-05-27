import pygame
from Map import Court
from player import Player
from shuttle import Shuttle
from AIbot import Bot
from game import Game

pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Badminton Game")
clock = pygame.time.Clock()

court = Court()
player = Player()
WIDTH, HEIGHT = screen.get_size()
bot = Bot()
game = Game(screen)

p_MIN_x = 320
p_MAX_x = 840
p_MIN_y = 200
p_MAX_y = 700

holding_m1 = False
hold_power = 0
max_power = 100

shuttle = Shuttle(WIDTH // 2, 350)
shuttle.z = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    mouse_pressed = pygame.mouse.get_pressed()[0]

    if mouse_pressed:
        holding_m1 = True
        hold_power = min(hold_power + 2, max_power)
    else:
        if holding_m1:
            player_hitbox_x = player.x + 90
            player_hitbox_y = player.y + 80
            in_range = (abs(shuttle.x - player_hitbox_x) < 80 and
                        abs((shuttle.y - shuttle.z) - player_hitbox_y) < 80)
            if in_range:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if not player.on_ground and shuttle.z > 15:
                    shuttle.smash(player.x, player.y, mouse_x, mouse_y, hold_power)
                else:
                    shuttle.launch_charged(player.x, player.y, mouse_x, mouse_y, hold_power)
        holding_m1 = False
        hold_power = 0

    # clamp player
    player.x = max(p_MIN_x, min(p_MAX_x, player.x))
    player.y = max(p_MIN_y, min(p_MAX_y, player.y))

    screen.fill((0, 0, 0))
    court.draw(screen)

    # only update when playing
    if game.state == "playing":
        player.update()
        bot.update(shuttle, player)
        shuttle.update()
    elif game.state == "countdown":
        player.update()
        shuttle.update()
        shuttle.z = 0
    
    player.draw(screen)
    shuttle.draw(screen)
    bot.draw(screen)
    game.update(shuttle, player, bot)
    game.draw(screen)

    # power bar
    if holding_m1:
        bar_x = int(player.x) + 140
        bar_y = int(player.y) + 50
        bar_width = 15
        bar_height = 60
        filled = int((hold_power / max_power) * bar_height)
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        if hold_power < 50:
            color = (0, 255, 0)
        elif hold_power < 80:
            color = (255, 165, 0)
        else:
            color = (255, 0, 0)
        pygame.draw.rect(screen, color, (bar_x, bar_y + bar_height - filled, bar_width, filled))
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)

    # restart
    keys = pygame.key.get_pressed()
    if keys[pygame.K_r] and game.state == "game_over":
        game = Game(screen)
        shuttle = Shuttle(WIDTH // 2, HEIGHT // 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()