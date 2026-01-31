import pygame
import random
import sys
import math

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800

# Colors - Modern palette
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
DARK_BG = (15, 15, 25)
LIGHT_GRAY = (240, 240, 245)
ACCENT_BLUE = (66, 135, 245)
ACCENT_PURPLE = (155, 89, 182)

# Card colors (to match) - Vibrant modern colors
CARD_COLORS = [
    (255, 107, 107),  # Red
    (74, 144, 226),   # Blue
    (46, 204, 113),   # Green
    (241, 196, 15),   # Yellow
    (155, 89, 182),   # Purple
    (26, 188, 156),   # Teal
    (230, 126, 34),   # Orange
    (52, 73, 94)      # Dark Blue
]

# Game variables
CARD_WIDTH = 100
CARD_HEIGHT = 100
CARDS_PER_ROW = 4
CARDS_PER_COL = 4
TOTAL_CARDS = CARDS_PER_ROW * CARDS_PER_COL
CARD_RADIUS = 15

# Timing
MATCH_TIME = 800  # Time to show matched cards before removing

class Particle:
    def __init__(self, x, y, vx, vy, color, life=30):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2  # Gravity
        self.life -= 1

    def draw(self, screen):
        alpha = int((self.life / self.max_life) * 255)
        color = tuple(int(c * (self.life / self.max_life)) for c in self.color)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 3)

class Card:
    def __init__(self, x, y, color, index):
        self.x = x
        self.y = y
        self.base_x = x
        self.base_y = y
        self.color = color
        self.index = index
        self.revealed = False
        self.matched = False
        self.flip_progress = 0
        self.scale = 1.0
        self.hover = False
        self.particles = []

    def update(self):
        # Smooth reveal animation
        if self.revealed and self.flip_progress < 1.0:
            self.flip_progress = min(1.0, self.flip_progress + 0.15)
        elif not self.revealed and self.flip_progress > 0.0:
            self.flip_progress = max(0.0, self.flip_progress - 0.15)
        
        # Hover effect
        if self.hover:
            self.scale = min(1.1, self.scale + 0.05)
        else:
            self.scale = max(1.0, self.scale - 0.05)
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)

    def draw(self, screen):
        if self.matched:
            return
        
        # Calculate current position with slight lift on hover
        current_y = self.y - (3 if self.hover else 0)
        
        # Calculate card width based on flip progress
        card_width = CARD_WIDTH * self.scale
        card_height = CARD_HEIGHT * self.scale
        offset_x = (CARD_WIDTH * self.scale - card_width) / 2
        offset_y = (CARD_HEIGHT * self.scale - card_height) / 2
        
        rect = pygame.Rect(
            self.x - (card_width - CARD_WIDTH) / 2,
            current_y - (card_height - CARD_HEIGHT) / 2,
            card_width,
            card_height
        )
        
        # Draw shadow
        shadow_rect = rect.copy()
        shadow_rect.y += 4
        self.draw_rounded_rect(screen, shadow_rect, (0, 0, 0, 40), CARD_RADIUS)
        
        # Draw card back (hidden side)
        if self.flip_progress < 0.5:
            self.draw_rounded_rect(screen, rect, (70, 130, 180), CARD_RADIUS)
            pygame.draw.rect(screen, (100, 160, 220), rect, 3, CARD_RADIUS)
            
            # Draw pattern on back
            for i in range(3):
                for j in range(3):
                    x = rect.x + 20 + i * 25
                    y = rect.y + 20 + j * 25
                    pygame.draw.circle(screen, (100, 160, 220), (int(x), int(y)), 3)
        else:
            # Draw card front (revealed side)
            self.draw_rounded_rect(screen, rect, self.color, CARD_RADIUS)
            pygame.draw.rect(screen, WHITE, rect, 3, CARD_RADIUS)
            
            # Draw decorative circles
            center_x = rect.centerx
            center_y = rect.centery
            pygame.draw.circle(screen, WHITE, (int(center_x), int(center_y)), 25)
            pygame.draw.circle(screen, self.color, (int(center_x), int(center_y)), 20)
            pygame.draw.circle(screen, WHITE, (int(center_x), int(center_y)), 15)
        
        # Draw particles
        for particle in self.particles:
            particle.draw(screen)

    def draw_rounded_rect(self, screen, rect, color, radius):
        """Draw a rounded rectangle"""
        pygame.draw.rect(screen, color, rect, border_radius=radius)

    def is_clicked(self, pos):
        rect = pygame.Rect(self.x - CARD_WIDTH/2, self.y - CARD_HEIGHT/2, CARD_WIDTH, CARD_HEIGHT)
        return rect.collidepoint(pos)

    def emit_particles(self):
        """Emit particles on match"""
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(self.x, self.y, vx, vy, self.color, 30))


class MemoryGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("✨ Memory Game - Find the Pairs ✨")
        self.clock = pygame.time.Clock()
        
        # Load or create fonts
        try:
            self.title_font = pygame.font.Font(None, 72)
            self.font = pygame.font.Font(None, 48)
            self.small_font = pygame.font.Font(None, 28)
        except:
            self.title_font = pygame.font.Font(None, 72)
            self.font = pygame.font.Font(None, 48)
            self.small_font = pygame.font.Font(None, 28)
        
        self.reset_game()

    def reset_game(self):
        self.cards = []
        self.score = 0
        self.moves = 0
        self.matches_found = 0
        self.first_card = None
        self.second_card = None
        self.is_checking = False
        self.check_timer = 0
        self.game_over = False
        self.game_over_time = 0
        
        # Create pairs of colors
        colors = CARD_COLORS[:TOTAL_CARDS // 2]
        pairs = colors + colors
        random.shuffle(pairs)
        
        # Create card grid - centered
        card_spacing_x = CARD_WIDTH + 20
        card_spacing_y = CARD_HEIGHT + 20
        grid_width = CARDS_PER_ROW * card_spacing_x
        grid_height = CARDS_PER_COL * card_spacing_y
        
        start_x = (SCREEN_WIDTH - grid_width) // 2 + CARD_WIDTH // 2
        start_y = 160 + (SCREEN_HEIGHT - 160 - grid_height) // 2 + CARD_HEIGHT // 2
        
        for i in range(TOTAL_CARDS):
            row = i // CARDS_PER_ROW
            col = i % CARDS_PER_ROW
            x = start_x + col * card_spacing_x
            y = start_y + row * card_spacing_y
            self.cards.append(Card(x, y, pairs[i], i))

    def handle_click(self, pos):
        if self.is_checking or self.game_over:
            return
        
        for card in self.cards:
            if card.is_clicked(pos) and not card.revealed and not card.matched:
                card.revealed = True
                
                if self.first_card is None:
                    self.first_card = card
                elif self.second_card is None:
                    self.second_card = card
                    self.is_checking = True
                    self.check_timer = pygame.time.get_ticks()
                    self.moves += 1
                
                return

    def check_match(self):
        if self.first_card and self.second_card:
            if self.first_card.color == self.second_card.color:
                # Match found
                self.first_card.matched = True
                self.second_card.matched = True
                self.first_card.emit_particles()
                self.second_card.emit_particles()
                self.matches_found += 1
                self.score += 100
                
                if self.matches_found == TOTAL_CARDS // 2:
                    self.game_over = True
                    self.game_over_time = pygame.time.get_ticks()
            else:
                # No match
                self.first_card.revealed = False
                self.second_card.revealed = False
                self.score = max(0, self.score - 5)
            
            self.first_card = None
            self.second_card = None
            self.is_checking = False

    def draw_gradient_bg(self):
        """Draw a gradient background"""
        for y in range(SCREEN_HEIGHT):
            color_ratio = y / SCREEN_HEIGHT
            r = int(20 + (100 - 20) * color_ratio)
            g = int(20 + (130 - 20) * color_ratio)
            b = int(30 + (180 - 30) * color_ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

    def draw_text_with_shadow(self, text, font, color, x, y):
        """Draw text with shadow effect"""
        shadow = font.render(text, True, (0, 0, 0, 100))
        text_surface = font.render(text, True, color)
        self.screen.blit(shadow, (x + 3, y + 3))
        self.screen.blit(text_surface, (x, y))

    def draw(self):
        # Draw gradient background
        self.draw_gradient_bg()
        
        # Draw decorative header
        header_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 140)
        pygame.draw.rect(self.screen, (30, 30, 50), header_rect)
        pygame.draw.line(self.screen, ACCENT_BLUE, (0, 140), (SCREEN_WIDTH, 140), 3)
        
        # Draw title
        title = self.title_font.render("✨ Memory Game ✨", True, WHITE)
        self.draw_text_with_shadow("✨ Memory Game ✨", self.title_font, ACCENT_BLUE, 
                                   SCREEN_WIDTH // 2 - title.get_width() // 2, 20)
        
        # Draw stats
        stats_text = f"Score: {self.score}  |  Matches: {self.matches_found}/{TOTAL_CARDS // 2}  |  Moves: {self.moves}"
        stats_surface = self.small_font.render(stats_text, True, WHITE)
        self.screen.blit(stats_surface, (SCREEN_WIDTH // 2 - stats_surface.get_width() // 2, 85))
        
        # Update and draw cards
        for card in self.cards:
            card.update()
            
            # Check hover
            mouse_pos = pygame.mouse.get_pos()
            card.hover = card.is_clicked(mouse_pos) and not self.is_checking and not self.game_over
            
            card.draw(self.screen)
        
        # Draw game over screen
        if self.game_over:
            # Semi-transparent overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            # Win message
            elapsed = (pygame.time.get_ticks() - self.game_over_time) / 1000
            scale = min(1.0, elapsed * 2)
            
            win_text = self.title_font.render(f"🎉 YOU WON! 🎉", True, (255, 215, 0))
            win_text_scaled = pygame.transform.scale(win_text, 
                                                     (int(win_text.get_width() * scale), 
                                                      int(win_text.get_height() * scale)))
            self.screen.blit(win_text_scaled, 
                            (SCREEN_WIDTH // 2 - win_text_scaled.get_width() // 2, 
                             SCREEN_HEIGHT // 2 - 100))
            
            # Final stats
            final_stats = f"Final Score: {self.score}  |  Matches: {self.matches_found}  |  Moves: {self.moves}"
            final_text = self.font.render(final_stats, True, WHITE)
            self.screen.blit(final_text, (SCREEN_WIDTH // 2 - final_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
            
            # Instructions
            restart_text = self.small_font.render("Press R to restart or Q to quit", True, ACCENT_BLUE)
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 100))
        
        pygame.display.flip()

    def run(self):
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        running = False
            
            # Check for match after delay
            if self.is_checking:
                current_time = pygame.time.get_ticks()
                if current_time - self.check_timer >= MATCH_TIME:
                    self.check_match()
            
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = MemoryGame()
    game.run()
