import pygame
from Map import Court
from player import Player
from shuttle import Shuttle
from AIbot import Bot


pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Badminton Game")
clock = pygame.time.Clock()

court = Court()
player = Player()
WIDTH, HEIGHT = screen.get_size()
Screen_Width = 2560
bot = Bot()

shuttle = Shuttle(WIDTH // 2, HEIGHT // 2)

running = True
while running:
    print(pygame.mouse.get_pos())
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                player_hitbox_x = player.x + 90
                player_hitbox_y = player.y + 80
                if (abs(shuttle.x - player_hitbox_x) < 80 and
                    abs(shuttle.y - player_hitbox_y) < 120):
                    mx, my = pygame.mouse.get_pos()
                    shuttle.launch(player.x, player.y, mx, my)
                    

    screen.fill((0, 0, 0))
    court.draw(screen)
    player.update()
    player.draw(screen)
    shuttle.update()   
    shuttle.draw(screen)
    bot.update(shuttle, player)
    bot.draw(screen)

    pygame.display.flip()
    clock.tick(60)
    

pygame.quit()