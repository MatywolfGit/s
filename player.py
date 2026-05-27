import pygame

class Player:
    def __init__(self):
        #Denne delen ble hjulpet med AI. Den importerer png sprite sheetet, deler framesene og kjører animasjonen ved å update hver frames
        idle_sheet = pygame.image.load("Models/KnightBasic/Idle/Knight_Idle_dir4.png").convert_alpha()
        
        run_sheet = pygame.image.load("Models/KnightBasic/Run/Knight_Run_dir4.png").convert_alpha()

        hit_sheet = pygame.image.load("Models/KnightBasic/Attack/Knight_Attack_dir4.png").convert_alpha()

        jump_sheet = pygame.image.load("Models/KnightBasic/Jump/Knight_Jump_dir4.png").convert_alpha()

        jumpSmash_sheet = pygame.image.load("Models/KnightPlayer/JumpAttack/Knight_JumpAttack_dir4.png").convert_alpha()


    

        self.idle_frames = self.slice_sheet(idle_sheet, 5, 4, 17)
        self.run_frames = self.slice_sheet(run_sheet, 3, 3, 7)
        self.hit_frames = self.slice_sheet(hit_sheet, 4, 4, 15)
        self.jump_frames = self.slice_sheet(jump_sheet, 4, 3, 11)
        self.jumpSmash_frames = self.slice_sheet(jumpSmash_sheet, 5, 5,13)
        

        self.state = "idle"
        self.hitting = False
        self.jumping = False
        self.jump_hitting = False

        self.frames = self.idle_frames  
        self.x = 500
        self.y = 400
        self.speed = 5
        self.frame_index = 0
        self.idle_animation_speed = 6
        self.run_animation_speed = 4
        self.hit_animation_speed = 2
        self.jump_animation_speed = 2.1
        self.jump_hit_animation_speed = 1.4
        self.counter = 0

        #Velocity
        self.vel_y = 0
        self.gravity = 0.8
        self.jump_x_speed = 2
        self.jump_start_y = 400
        self.on_ground = True
        self.jumping = False


    def slice_sheet(self, sheet, cols, rows, total_frames):
        frames = []
        frame_width = sheet.get_width() // cols
        frame_height = sheet.get_height() // rows

        for row in range(rows):
         for col in range(cols):
            if len(frames) >= total_frames:
                break
            frame = sheet.subsurface((col * frame_width, row * frame_height, frame_width, frame_height))
            frame = pygame.transform.scale(frame, (270, 270))
            frames.append(frame)
        return frames


    def update(self):
        keys = pygame.key.get_pressed()
        moving = False
        
        #M1 system 
        if pygame.mouse.get_pressed()[0] and self.on_ground and not self.hitting and not self.jump_hitting:
            self.state = "hit"
            self.frames = self.hit_frames
            self.frame_index = 0
            self.hitting = True
            self.counter = 0

        
        #movement
        if keys[pygame.K_a]:
            self.x -= self.speed
            moving = True
        if keys[pygame.K_d]:
            self.x += self.speed
            moving = True
        if keys[pygame.K_w]:
            self.y -= self.speed
            moving = True
        if keys[pygame.K_s]:
            self.y += self.speed
            moving = True
        
        #Jump system
        if keys[pygame.K_SPACE] and self.on_ground:
         self.jump_start_y = self.y
         self.vel_y = -15
         self.vel_x = -self.jump_x_speed if keys[pygame.K_a] else self.jump_x_speed if keys[pygame.K_d] else 0
         self.on_ground = False
         self.state = "jump"
         self.frames = self.jump_frames
         self.frame_index = 0
         self.counter = 0
         self.jumping = True

        if not self.on_ground:
             self.vel_y += self.gravity
             self.y += self.vel_y
             self.x += self.vel_x

             if self.y >= self.jump_start_y:
                self.y = self.jump_start_y
                self.vel_y = 0
                self.vel_x = 0
                self.on_ground = True
                self.jumping = False
                if moving:
                    self.state = "run"
                    self.frames = self.run_frames
                else:
                    self.state = "idle"
                    self.frames = self.idle_frames

        if pygame.mouse.get_pressed()[0] and not self.on_ground and not self.hitting:
            self.state = "jump_hit"
            self.frames = self.jumpSmash_frames
            self.frame_index = 0
            self.counter = 0
            self.jump_hitting = True


        # switch animation based on movement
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


        if pygame.mouse.get_pressed()[0] and self.jumping and not self.jump_hitting:
            self.state = "jump_hit"
            self.frames = self.jumpSmash_frames
            self.frame_index = 0
            self.counter = 0
            self.jump_hitting = True

        #cycle frames
        self.counter += 1
        if self.counter >= speed:
                self.counter = 0
                self.frame_index += 1
                if self.frame_index >= len(self.frames):
                    self.frame_index = 0

                    if self.hitting or self.jump_hitting:
                        self.hitting = False
                        self.jump_hitting = False
                        if self.jump_hitting:
                            self.jump_hitting = False
                            if self.jumping:
                                self.state = "jump"
                                self.frames = self.jump_frames
                            elif moving:
                                self.state = "run"
                                self.frames = self.run_frames
                            else:
                                self.state = "idle"
                                self.frames = self.idle_frames
      
    def draw(self, screen):
        if self.frame_index >= len(self.frames):
            self.frame_index = 0
        screen.blit(self.frames[self.frame_index], (self.x, self.y))

        pygame.draw.rect(screen, (255, 0, 0), (self.x + 100, self.y + 50 , 80, 100), 2)