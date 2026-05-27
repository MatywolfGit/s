import pygame

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.score_player = 0
        self.score_bot = 0
        self.max_score = 11
        self.state = "playing"  # playing, point_scored, countdown
        
        self.point_timer = 0
        self.point_duration = 180  # 3 seconds at 60fps
        self.countdown_timer = 0
        self.countdown_duration = 180  # 3 seconds
        self.countdown_number = 3
        
        self.last_scorer = None  # "player" or "bot"
        
        # fonts
        self.score_font = pygame.font.SysFont("Arial", 80, bold=True)
        self.point_font = pygame.font.SysFont("Arial", 120, bold=True)
        self.countdown_font = pygame.font.SysFont("Arial", 150, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 40)

    def check_point(self, shuttle, player, bot):
        if self.state != "playing":
            return

        # shuttle hits ground on player side
        if shuttle.z <= 0 and shuttle.vx == 0 and shuttle.vy == 0:
            if shuttle.y > 350:  # player side
                self.score_bot += 1
                self.last_scorer = "bot"
                self.trigger_point(shuttle, player, bot)
            elif shuttle.y < 350:  # bot side
                self.score_player += 1
                self.last_scorer = "player"
                self.trigger_point(shuttle, player, bot)

    def trigger_point(self, shuttle, player, bot):
        self.state = "point_scored"
        self.point_timer = 0
        # freeze positions — save them
        self.frozen_player_x = player.x
        self.frozen_player_y = player.y
        self.frozen_bot_x = bot.x
        self.frozen_bot_y = bot.y

    def reset_positions(self, shuttle, player, bot):
        # reset player and bot to start positions
        player.x = 500
        player.y = 500
        bot.x = 640
        bot.y = 150

        # shuttle goes to scorer's side
        if self.last_scorer == "player":
            shuttle.x = 500
            shuttle.y = 450
        else:
            shuttle.x = 640
            shuttle.y = 200

        shuttle.vx = 0
        shuttle.vy = 0
        shuttle.vz = 0
        shuttle.z = 0

    def update(self, shuttle, player, bot):
        if self.state == "playing":
            self.check_point(shuttle, player, bot)

        elif self.state == "point_scored":
            self.point_timer += 1
            if self.point_timer >= self.point_duration:
                self.state = "countdown"
                self.countdown_timer = 0
                self.countdown_number = 3
                self.reset_positions(shuttle, player, bot)

        elif self.state == "countdown":
            self.countdown_timer += 1
            self.countdown_number = 3 - int(self.countdown_timer / 60)
            if self.countdown_timer >= self.countdown_duration:
                self.state = "playing"

        # check win condition
        if self.score_player >= self.max_score or self.score_bot >= self.max_score:
            self.state = "game_over"

    def draw(self, screen):
        # score display — top center
        player_score_text = self.score_font.render(str(self.score_player), True, (255, 255, 255))
        bot_score_text = self.score_font.render(str(self.score_bot), True, (255, 100, 100))

        screen.blit(player_score_text, (screen.get_width() // 2 - 80, 20))
        screen.blit(bot_score_text, (screen.get_width() // 2 + 20, 20))

        # separator
        sep = self.score_font.render("-", True, (255, 255, 255))
        screen.blit(sep, (screen.get_width() // 2 - 20, 20))

        if self.state == "point_scored":
            self._draw_point_animation(screen)

        elif self.state == "countdown":
            self._draw_countdown(screen)

        elif self.state == "game_over":
            self._draw_game_over(screen)

    def _draw_point_animation(self, screen):
        # dark overlay
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))

        # who scored
        if self.last_scorer == "player":
            text = self.point_font.render("POINT!", True, (255, 255, 100))
            sub = self.small_font.render("You scored!", True, (255, 255, 255))
        else:
            text = self.point_font.render("POINT!", True, (255, 100, 100))
            sub = self.small_font.render("Bot scored!", True, (255, 255, 255))

        # animate scale based on timer
        scale = 1.0 + 0.3 * (1 - self.point_timer / self.point_duration)
        scaled = pygame.transform.scale(text, (int(text.get_width() * scale), int(text.get_height() * scale)))
        rect = scaled.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 - 50))
        screen.blit(scaled, rect)
        sub_rect = sub.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 80))
        screen.blit(sub, sub_rect)

        # scores
        score_text = self.score_font.render(f"{self.score_player}  -  {self.score_bot}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 140))
        screen.blit(score_text, score_rect)

    def _draw_countdown(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        screen.blit(overlay, (0, 0))

        if self.countdown_number > 0:
            text = self.countdown_font.render(str(self.countdown_number), True, (255, 255, 255))
        else:
            text = self.countdown_font.render("GO!", True, (100, 255, 100))

        rect = text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
        screen.blit(text, rect)

    def _draw_game_over(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        if self.score_player >= self.max_score:
            text = self.point_font.render("YOU WIN!", True, (255, 255, 100))
        else:
            text = self.point_font.render("YOU LOSE!", True, (255, 100, 100))

        rect = text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 - 50))
        screen.blit(text, rect)

        score_text = self.score_font.render(f"{self.score_player}  -  {self.score_bot}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 80))
        screen.blit(score_text, score_rect)

        restart = self.small_font.render("Press R to restart", True, (200, 200, 200))
        restart_rect = restart.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 160))
        screen.blit(restart, restart_rect)