import pygame
import random
from enum import Enum
from collections import deque
import sys
import math

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 900
GRID_WIDTH = 10
BLOCK_SIZE = 60
GRID_HEIGHT = 15
FPS = 60
SIDE_PANEL_WIDTH = 300

# Colors - Modern Vibrant Palette
BG_DARK = (15, 15, 35)
BG_GRID = (30, 30, 60)
ACCENT_COLOR = (100, 200, 255)
PANEL_BG = (25, 25, 50)
WHITE = (255, 255, 255)
GRAY = (100, 100, 120)
GRAY_DARK = (50, 50, 70)

# Tetris piece colors - Vibrant with depth
PIECE_COLORS = {
    'I': (0, 240, 255),      # Cyan
    'O': (255, 240, 0),       # Yellow
    'T': (220, 0, 255),       # Magenta
    'S': (100, 255, 100),     # Green
    'Z': (255, 80, 80),       # Red
    'J': (100, 150, 255),     # Blue
    'L': (255, 180, 80)       # Orange
}

# Darker shades for shadows
PIECE_SHADOWS = {
    'I': (0, 180, 220),
    'O': (220, 200, 0),
    'T': (180, 0, 220),
    'S': (70, 220, 70),
    'Z': (220, 40, 40),
    'J': (70, 100, 220),
    'L': (220, 140, 40)
}

# Tetris piece shapes (in rotation states)
PIECES = {
    'I': [
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(0, 0), (0, 1), (0, 2), (0, 3)],
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(0, 0), (0, 1), (0, 2), (0, 3)]
    ],
    'O': [
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)]
    ],
    'T': [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(0, 0), (0, 1), (1, 1), (0, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)]
    ],
    'S': [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(0, 0), (0, 1), (1, 1), (1, 2)]
    ],
    'Z': [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(1, 0), (0, 1), (1, 1), (0, 2)]
    ],
    'J': [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 0)],
        [(0, 0), (0, 1), (0, 2), (1, 2)]
    ],
    'L': [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 0)],
        [(0, 0), (1, 0), (1, 1), (1, 2)]
    ]
}


class GameState:
    def __init__(self):
        self.board = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = None
        self.current_x = GRID_WIDTH // 2
        self.current_y = 0
        self.current_rotation = 0
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False
        self.next_piece = None
        self.spawn_new_piece()
        self.animation_frame = 0

    def spawn_new_piece(self):
        self.current_piece = self.next_piece if self.next_piece else random.choice(list(PIECES.keys()))
        self.next_piece = random.choice(list(PIECES.keys()))
        self.current_rotation = 0
        self.current_x = GRID_WIDTH // 2 - 1
        self.current_y = 0

        if self.is_collision():
            self.game_over = True

    def get_current_piece_blocks(self):
        if not self.current_piece:
            return []
        
        piece_blocks = PIECES[self.current_piece][self.current_rotation]
        return [(self.current_x + x, self.current_y + y) for x, y in piece_blocks]

    def is_collision(self, offset_x=0, offset_y=0, rotation=None):
        if rotation is None:
            rotation = self.current_rotation

        piece_blocks = PIECES[self.current_piece][rotation]
        
        for x, y in piece_blocks:
            new_x = self.current_x + x + offset_x
            new_y = self.current_y + y + offset_y
            
            # Check boundaries
            if new_x < 0 or new_x >= GRID_WIDTH or new_y >= GRID_HEIGHT:
                return True
            
            # Check collision with placed blocks
            if new_y >= 0 and self.board[new_y][new_x] is not None:
                return True
        
        return False

    def move_left(self):
        if not self.is_collision(offset_x=-1):
            self.current_x -= 1

    def move_right(self):
        if not self.is_collision(offset_x=1):
            self.current_x += 1

    def rotate(self):
        new_rotation = (self.current_rotation + 1) % len(PIECES[self.current_piece])
        if not self.is_collision(rotation=new_rotation):
            self.current_rotation = new_rotation

    def move_down(self):
        if not self.is_collision(offset_y=1):
            self.current_y += 1
            return True
        else:
            self.place_piece()
            self.clear_lines()
            self.spawn_new_piece()
            return False

    def place_piece(self):
        for x, y in self.get_current_piece_blocks():
            if y >= 0:
                self.board[y][x] = self.current_piece

    def clear_lines(self):
        lines_cleared = 0
        new_board = []
        cleared_row_indices = []
        
        for i, row in enumerate(self.board):
            if None not in row:
                lines_cleared += 1
                cleared_row_indices.append(i)
            else:
                new_board.append(row)
        
        # Add empty rows at the top
        for _ in range(lines_cleared):
            new_board.insert(0, [None for _ in range(GRID_WIDTH)])
        
        self.board = new_board
        
        # Update score and level
        self.lines_cleared += lines_cleared
        self.level = 1 + (self.lines_cleared // 10)
        
        if lines_cleared == 1:
            self.score += 100
        elif lines_cleared == 2:
            self.score += 300
        elif lines_cleared == 3:
            self.score += 500
        elif lines_cleared >= 4:
            self.score += 1200
        
        return lines_cleared

    def drop_piece(self):
        while self.move_down():
            pass


class TetrisGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("✨ TETRIS ULTRA ✨")
        self.clock = pygame.time.Clock()
        self.font_title = pygame.font.Font(None, 64)
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        self.state = GameState()
        self.game_start_time = pygame.time.get_ticks()
        self.particles = []
        self.grid_offset_x = 50
        self.grid_offset_y = 50
        
    def create_particle(self, x, y, color):
        """Create a particle for visual effects"""
        self.particles.append({
            'x': x,
            'y': y,
            'vx': random.uniform(-3, 3),
            'vy': random.uniform(-5, -1),
            'life': 30,
            'color': color
        })
    
    def update_particles(self):
        """Update particle animation"""
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.2  # gravity
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                self.particles.remove(particle)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.state.move_left()
                elif event.key == pygame.K_RIGHT:
                    self.state.move_right()
                elif event.key == pygame.K_UP:
                    self.state.rotate()
                elif event.key == pygame.K_SPACE:
                    self.state.drop_piece()
                elif event.key == pygame.K_p:
                    self.state.paused = not self.state.paused
                elif event.key == pygame.K_r:
                    self.state = GameState()
                elif event.key == pygame.K_ESCAPE:
                    return False
        
        return True

    def update(self):
        if not self.state.game_over and not self.state.paused:
            self.state.move_down()
            self.state.animation_frame += 1
        
        self.update_particles()
    
    def draw_gradient_rect(self, surface, color1, color2, rect):
        """Draw a rectangle with gradient"""
        x, y, width, height = rect
        for i in range(height):
            ratio = i / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            pygame.draw.line(surface, (r, g, b), (x, y + i), (x + width, y + i))
    
    def draw_block(self, x, y, piece_type, shadow=False):
        """Draw a styled block with depth"""
        color = PIECE_SHADOWS[piece_type] if shadow else PIECE_COLORS[piece_type]
        rect = (x, y, BLOCK_SIZE, BLOCK_SIZE)
        
        # Draw main block with slight transparency effect
        pygame.draw.rect(self.screen, color, rect)
        
        # Draw highlight on top-left
        if not shadow:
            highlight_color = tuple(min(c + 80, 255) for c in color)
            pygame.draw.line(self.screen, highlight_color, (x + 2, y + 2), (x + BLOCK_SIZE - 2, y + 2), 3)
            pygame.draw.line(self.screen, highlight_color, (x + 2, y + 2), (x + 2, y + BLOCK_SIZE - 2), 3)
        
        # Draw border
        border_color = tuple(max(0, c - 50) for c in color)
        pygame.draw.rect(self.screen, border_color, rect, 3)
    
    def draw_side_panel(self):
        """Draw the side panel with next piece and stats"""
        panel_x = self.grid_offset_x + GRID_WIDTH * BLOCK_SIZE + 20
        
        # Panel background with gradient
        panel_rect = pygame.Rect(panel_x, self.grid_offset_y, SIDE_PANEL_WIDTH - 10, 
                                 GRID_HEIGHT * BLOCK_SIZE)
        pygame.draw.rect(self.screen, PANEL_BG, panel_rect)
        pygame.draw.rect(self.screen, ACCENT_COLOR, panel_rect, 2)
        
        # Next piece title
        title = self.font_medium.render("NEXT", True, ACCENT_COLOR)
        self.screen.blit(title, (panel_x + 20, self.grid_offset_y + 20))
        
        # Draw next piece preview
        next_piece_blocks = PIECES[self.state.next_piece][0]
        preview_y = self.grid_offset_y + 80
        preview_x = panel_x + 40
        
        for dx, dy in next_piece_blocks:
            self.draw_block(preview_x + dx * 30, preview_y + dy * 30, self.state.next_piece)
        
        # Score section
        score_y = preview_y + 150
        score_label = self.font_small.render("SCORE", True, WHITE)
        self.screen.blit(score_label, (panel_x + 20, score_y))
        score_text = self.font_large.render(str(self.state.score), True, ACCENT_COLOR)
        self.screen.blit(score_text, (panel_x + 20, score_y + 40))
        
        # Level section
        level_y = score_y + 120
        level_label = self.font_small.render("LEVEL", True, WHITE)
        self.screen.blit(level_label, (panel_x + 20, level_y))
        level_text = self.font_large.render(str(self.state.level), True, ACCENT_COLOR)
        self.screen.blit(level_text, (panel_x + 20, level_y + 40))
        
        # Lines section
        lines_y = level_y + 120
        lines_label = self.font_small.render("LINES", True, WHITE)
        self.screen.blit(lines_label, (panel_x + 20, lines_y))
        lines_text = self.font_large.render(str(self.state.lines_cleared), True, ACCENT_COLOR)
        self.screen.blit(lines_text, (panel_x + 20, lines_y + 40))

    def draw(self):
        # Beautiful gradient background
        self.screen.fill(BG_DARK)
        
        # Draw background grid pattern
        for x in range(0, WINDOW_WIDTH, 40):
            pygame.draw.line(self.screen, (40, 40, 80, 30), (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, 40):
            pygame.draw.line(self.screen, (40, 40, 80, 30), (0, y), (WINDOW_WIDTH, y), 1)
        
        # Draw grid background
        grid_rect = pygame.Rect(self.grid_offset_x, self.grid_offset_y, 
                               GRID_WIDTH * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE)
        pygame.draw.rect(self.screen, BG_GRID, grid_rect)
        pygame.draw.rect(self.screen, ACCENT_COLOR, grid_rect, 3)
        
        # Draw placed blocks with depth
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.state.board[y][x] is not None:
                    piece_type = self.state.board[y][x]
                    block_x = self.grid_offset_x + x * BLOCK_SIZE
                    block_y = self.grid_offset_y + y * BLOCK_SIZE
                    self.draw_block(block_x, block_y, piece_type)
        
        # Draw current piece
        if self.state.current_piece:
            for x, y in self.state.get_current_piece_blocks():
                block_x = self.grid_offset_x + x * BLOCK_SIZE
                block_y = self.grid_offset_y + y * BLOCK_SIZE
                self.draw_block(block_x, block_y, self.state.current_piece)
        
        # Draw particles
        for particle in self.particles:
            alpha = int(255 * (particle['life'] / 30))
            color = particle['color']
            pygame.draw.circle(self.screen, color, 
                             (int(particle['x']), int(particle['y'])), 4)
        
        # Draw side panel
        self.draw_side_panel()
        
        # Draw title
        title = self.font_title.render("TETRIS", True, ACCENT_COLOR)
        title_rect = title.get_rect(centerx=self.grid_offset_x + GRID_WIDTH * BLOCK_SIZE // 2,
                                    y=10)
        self.screen.blit(title, title_rect)
        
        # Draw game over screen
        if self.state.game_over:
            # Overlay
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BG_DARK)
            self.screen.blit(overlay, (0, 0))
            
            # Game over text
            game_over_text = self.font_title.render("GAME OVER", True, (255, 80, 80))
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 100))
            self.screen.blit(game_over_text, text_rect)
            
            final_score = self.font_large.render(f"Final Score: {self.state.score}", True, ACCENT_COLOR)
            score_rect = final_score.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(final_score, score_rect)
            
            restart_text = self.font_medium.render("Press R to restart or ESC to quit", True, WHITE)
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 100))
            self.screen.blit(restart_text, restart_rect)
        
        # Draw paused screen
        if self.state.paused:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(150)
            overlay.fill(BG_DARK)
            self.screen.blit(overlay, (0, 0))
            
            paused_text = self.font_title.render("PAUSED", True, ACCENT_COLOR)
            text_rect = paused_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(paused_text, text_rect)
            
            resume_text = self.font_medium.render("Press P to resume", True, WHITE)
            resume_rect = resume_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80))
            self.screen.blit(resume_text, resume_rect)
        
        pygame.display.flip()

    def run(self):
        running = True
        
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = TetrisGame()
    game.run()
