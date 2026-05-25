import pygame

class Court:
    def __init__(self):
        self.image = pygame.image.load("Models/BadmintonCourt.png").convert()
        

    def draw(self, screen):
        screen.blit(self.image, (0, 0))
        pygame.draw.rect(screen, (255, 0, 0), (590 - 150, 235- 10, 540, 50), 2)
        self.image = pygame.transform.scale(self.image, (screen.get_width(), screen.get_height()))
