#AI genererte ballen dersom eg ville fokusere mer på gameplay istedenfor visuals

import pygame
import math

class Shuttle:
    def __init__(self, x, y):
        self.x = x
        self.y = y

        self.vx = 0
        self.vy = 0

        self.z = 0
        self.vz = 0

        self.gravity = 0.4

        self.trail = []

        self.sprite = self.create_shuttle()

    # ---------------- CREATE Shuttle ----------------

    def create_shuttle(self):
        surf = pygame.Surface((40, 20), pygame.SRCALPHA)

        pygame.draw.polygon(
            surf,
            (240, 240, 240),
            [(0, 10), (20, 0), (20, 20)]
        )

        pygame.draw.line(surf, (200, 200, 200), (5, 10), (20, 2), 1)
        pygame.draw.line(surf, (200, 200, 200), (5, 10), (20, 18), 1)

        pygame.draw.circle(surf, (50, 50, 50), (28, 10), 5)

        return surf

    # Update gravity and launch
    def update(self):
        self.vz -= self.gravity
        self.z += self.vz

        self.x += self.vx
        self.y += self.vy

        self.vx *= 0.97
        self.vy *= 0.97

        self.trail.append((self.x, self.y - self.z))
        if len(self.trail) > 8:
            self.trail.pop(0)

        if self.z <= 0:
            self.z = 0
            self.vy = 0
            self.vz = 0
            self.vz = 0

            Net_x = 700
            Net_y = 250
            if abs(self.x - Net_x) <10 and self.y - self.z > Net_y:
             self.vx *= 0.3
             self.vy *= 0.3
             self.vz = 0

        

    def launch(self, player_x, player_y, mouse_x, mouse_y, power=13):
        dx = mouse_x - player_x
        dy = mouse_y - player_y
        dist = math.sqrt(dx**2 + dy**2)
        if dist == 0:
            return

        self.vx = (dx / dist) * power
        self.vy = (dy / dist) * power
        self.vz = 15  # upward arc
        self.z = 0
        

        NET_X = 541
        NET_Y = 543
        NET_WIDTH = 150

        if abs(self.x - NET_X) < NET_WIDTH and abs(self.y - NET_Y) < 10:
         self.vx *= -0.3
         self.vy *= 0.3
         self.vz = 0


    def hit(self, player_x, player_y, mouse_x, mouse_y):
        player_hitbox_x = player_x + 90
        player_hitbox_y = player_y + 80
        if (abs(self.x - player_hitbox_x) < 80 and
         abs(self.y - player_hitbox_y) < 120):
         self.launch(player_x, player_y, mouse_x, mouse_y)
         return True
        return False

    # Shadow on shuttle

    def draw_shadow(self, screen):

        size = max(8, 18 - int(self.z * 0.05))

        shadow = pygame.Surface((size * 2, size), pygame.SRCALPHA)

        pygame.draw.ellipse(
            shadow,
            (0, 0, 0, 80),
            (0, 0, size * 2, size)
        )

        screen.blit(shadow, (self.x - size, self.y - size // 2))

    # Draw the shuttle on the screen

    def draw(self, screen):

        self.draw_shadow(screen)

        angle = math.degrees(math.atan2(-self.vy, self.vx))

        rotated = pygame.transform.rotate(self.sprite, angle)

        rect = rotated.get_rect(center=(self.x, self.y - self.z))

        screen.blit(rotated, rect)