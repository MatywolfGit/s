import pygame
import math
import random

class Bot:
    def __init__(self):
        idle_sheet = pygame.image.load("Models/KnightBasic/Idle/Knight_Idle_dir4.png").convert_alpha()
        run_sheet = pygame.image.load("Models/KnightBasic/Run/Knight_Run_dir4.png").convert_alpha()
        hit_sheet = pygame.image.load("Models/KnightBasic/Attack/Knight_Attack_dir4.png").convert_alpha()
        jump_sheet = pygame.image.load("Models/KnightBasic/Jump/Knight_Jump_dir4.png").convert_alpha()
        jumpSmash_sheet = pygame.image.load("Models/KnightPlayer/JumpAttack/Knight_JumpAttack_dir4.png").convert_alpha()

        self.idle_frames = self.slice_sheet(idle_sheet, 5, 4, 17)
        self.run_frames = self.slice_sheet(run_sheet, 3, 3, 7)
        self.hit_frames = self.slice_sheet(hit_sheet, 4, 4, 15)
        self.jump_frames = self.slice_sheet(jump_sheet, 4, 3, 11)
        self.jumpSmash_frames = self.slice_sheet(jumpSmash_sheet, 5, 5, 13)

        self.state = "idle"
        self.hitting = False
        self.jumping = False
        self.jump_hitting = False
        self.on_ground = True
        self.frames = self.idle_frames
        self.x = 640
        self.y = 150
        self.speed = 3
        self.frame_index = 0
        self.idle_animation_speed = 6
        self.run_animation_speed = 4
        self.hit_animation_speed = 2
        self.jump_animation_speed = 2.1
        self.jump_hit_animation_speed = 1.4
        self.counter = 0
        self.vel_y = 0
        self.vel_x = 0
        self.gravity = 0.8
        self.jump_x_speed = 2
        self.jump_start_y = 150

        # bot boundaries
        self.min_x = 528
        self.max_x = 870
        self.min_y = 100
        self.max_y = 212  # net barrier y

        # AI variables
        self.target_x = self.x
        self.target_y = self.y
        self.reaction_timer = 0
        self.reaction_delay = 40
        self.center_x = 700
        self.center_y = 160

    def slice_sheet(self, sheet, cols, rows, total_frames):
        frames = []
        frame_width = sheet.get_width() // cols
        frame_height = sheet.get_height() // rows
        for row in range(rows):
            for col in range(cols):
                if len(frames) >= total_frames:
                    break
                frame = sheet.subsurface((col * frame_width, row * frame_height, frame_width, frame_height))
                frame = pygame.transform.scale(frame, (150, 150))
                # tint red — only visible pixels
                tinted = frame.copy()
                red_surface = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
                red_surface.fill((255, 80, 80, 80))
                tinted.blit(red_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                frames.append(tinted)
        return frames

    def predict_landing(self, shuttle):
        x, y, z = shuttle.x, shuttle.y, shuttle.z
        vx, vy, vz = shuttle.vx, shuttle.vy, shuttle.vz
        gravity = shuttle.gravity
        for _ in range(200):
            vz -= gravity
            z += vz
            x += vx
            y += vy
            vx *= 0.97
            vy *= 0.97
            if z <= 0:
                return x, y
        return x, y

    def update(self, shuttle, player):
        moving = False

        # always chase shuttle if it's coming toward bot's side
        if shuttle.vy < 0 or shuttle.vx != 0:
            self.target_x = shuttle.x
            self.target_y = shuttle.y
        else:
            # reaction timer for prediction
            self.reaction_timer += 1
            if self.reaction_timer >= self.reaction_delay:
                self.reaction_timer = 0
                if random.random() < 0.6:
                    self.target_x, self.target_y = self.predict_landing(shuttle)
                else:
                    self.target_x = shuttle.x
                    self.target_y = shuttle.y

        # if shuttle is still, return to center
        if shuttle.vx == 0 and shuttle.vy == 0:
            self.target_x = self.center_x
            self.target_y = self.center_y

        # move toward target
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx**2 + dy**2)

        if dist > 5:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            moving = True

        # clamp to boundaries
        self.x = max(self.min_x, min(self.max_x, self.x))
        self.y = max(self.min_y, min(self.max_y, self.y))

        # hit shuttle if close enough
        bot_hitbox_x = self.x + 45
        bot_hitbox_y = self.y + 40
        if (abs(shuttle.x - bot_hitbox_x) < 60 and
                abs(shuttle.y - bot_hitbox_y) < 80):
            target_x = player.x + random.randint(-100, 100)
            target_y = player.y + random.randint(-50, 50)
            shuttle.launch(self.x, self.y, target_x, target_y)
            if not self.on_ground:
                self.state = "jump_hit"
                self.frames = self.jumpSmash_frames
                self.frame_index = 0
                self.counter = 0
                self.jump_hitting = True
            else:
                self.state = "hit"
                self.frames = self.hit_frames
                self.frame_index = 0
                self.counter = 0
                self.hitting = True

        # animation switch
        if not self.hitting and not self.jumping and not self.jump_hitting:
            if moving and self.state != "run":
                self.state = "run"
                self.frames = self.run_frames
                self.frame_index = 0
                self.counter = 0
            elif not moving and self.state != "idle":
                self.state = "idle"
                self.frames = self.idle_frames
                self.frame_index = 0
                self.counter = 0

        # pick speed
        if self.state == "idle":
            speed = self.idle_animation_speed
        elif self.state == "run":
            speed = self.run_animation_speed
        elif self.state == "hit":
            speed = self.hit_animation_speed
        elif self.state == "jump":
            speed = self.jump_animation_speed
        elif self.state == "jump_hit":
            speed = self.jump_hit_animation_speed
        else:
            speed = self.idle_animation_speed

        # cycle frames
        self.counter += 1
        if self.counter >= speed:
            self.counter = 0
            self.frame_index += 1
            if self.frame_index >= len(self.frames):
                self.frame_index = 0
                if self.hitting:
                    self.hitting = False
                if self.jump_hitting:
                    self.jump_hitting = False
                if moving:
                    self.state = "run"
                    self.frames = self.run_frames
                else:
                    self.state = "idle"
                    self.frames = self.idle_frames

    def draw(self, screen):
        if self.frame_index >= len(self.frames):
            self.frame_index = 0
        screen.blit(self.frames[self.frame_index], (self.x, self.y))
        pygame.draw.rect(screen, (255, 0, 0), (self.x + 45, self.y + 40, 60, 80), 2)