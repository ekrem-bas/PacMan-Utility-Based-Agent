import pygame
from constants import *

# 0 = Path, 1 = Wall, 2 = Dot, 3 = Power Pellet, 4 = Ghost House
MAZE_LAYOUT = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,1,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,3,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,3,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,2,1],
    [1,2,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,2,1],
    [1,2,2,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,2,2,1],
    [1,1,1,1,1,1,2,1,1,1,1,1,0,1,1,0,1,1,1,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,1,1,1,0,1,1,0,1,1,1,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,0,0,0,0,0,0,0,0,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,4,4,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,4,4,4,4,4,4,1,0,1,1,2,1,1,1,1,1,1],
    [0,0,0,0,0,0,2,0,0,0,1,4,4,4,4,4,4,1,0,0,0,2,0,0,0,0,0,0],
    [1,1,1,1,1,1,2,1,1,0,1,4,4,4,4,4,4,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,0,0,0,0,0,0,0,0,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,1,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,2,1,1,1,1,2,1,1,1,1,1,2,1,1,2,1,1,1,1,1,2,1,1,1,1,2,1],
    [1,3,2,2,1,1,2,2,2,2,2,2,2,0,0,2,2,2,2,2,2,2,1,1,2,2,3,1],
    [1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,2,1,1,1],
    [1,1,1,2,1,1,2,1,1,2,1,1,1,1,1,1,1,1,2,1,1,2,1,1,2,1,1,1],
    [1,2,2,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,1,1,2,2,2,2,2,2,1],
    [1,2,1,1,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,1,1,2,1],
    [1,2,1,1,1,1,1,1,1,1,1,1,2,1,1,2,1,1,1,1,1,1,1,1,1,1,2,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

class Maze:
    def __init__(self):
        self.layout = [row[:] for row in MAZE_LAYOUT]
        self.total_dots = self.count_dots()
        self.dots_eaten = 0
        
    def count_dots(self):
        """Counts all dots and power pellets"""
        count = 0
        for row in self.layout:
            for cell in row:
                if cell == 2 or cell == 3:
                    count += 1
        return count
    
    def draw(self, screen):
        """Draw the maze"""
        self.draw_maze(screen, 0)
    
    def draw_maze(self, screen, offset_y):
        """Draw maze with Y-axis offset"""
        for y, row in enumerate(self.layout):
            for x, cell in enumerate(row):
                pos_x = x * TILE_SIZE
                pos_y = y * TILE_SIZE + offset_y
                
                if cell == 1:
                    # Draw walls
                    pygame.draw.rect(screen, BLUE, (pos_x, pos_y, TILE_SIZE, TILE_SIZE))
                    pygame.draw.rect(screen, DARK_BLUE, (pos_x, pos_y, TILE_SIZE, TILE_SIZE), 2)
                
                elif cell == 2:
                    # Draw dots
                    pygame.draw.circle(screen, WHITE, 
                                     (pos_x + TILE_SIZE // 2, pos_y + TILE_SIZE // 2), 3)
                
                elif cell == 3:
                    # Draw power pellets
                    pygame.draw.circle(screen, WHITE, 
                                     (pos_x + TILE_SIZE // 2, pos_y + TILE_SIZE // 2), 8)
    
    def is_wall_or_ghost_house(self, x, y):
        """Check if requested position is wall or ghost house"""
        grid_x = int(x // TILE_SIZE)
        grid_y = int(y // TILE_SIZE)
        
        if 0 <= grid_y < len(self.layout) and 0 <= grid_x < len(self.layout[0]):
            cell = self.layout[grid_y][grid_x]
            return cell == 1 or cell == 4  # Wall or ghost house
        return True
    
    def eat_dot(self, x, y):
        """Eat dot or power pellet at requested position"""
        grid_x = int(x // TILE_SIZE)
        grid_y = int(y // TILE_SIZE)
        
        if 0 <= grid_y < len(self.layout) and 0 <= grid_x < len(self.layout[0]):
            cell = self.layout[grid_y][grid_x]
            if cell == 2:  # Normal pellet
                self.layout[grid_y][grid_x] = 0
                self.dots_eaten += 1
                return DOT_POINTS, False
            elif cell == 3:  # Power pellet
                self.layout[grid_y][grid_x] = 0
                self.dots_eaten += 1
                return POWER_PELLET_POINTS, True
        return 0, False
    
    def is_complete(self):
        """Check if all dots have been eaten"""
        return self.dots_eaten >= self.total_dots
    
    def get_valid_moves(self, x, y):
        """Get list of valid directions"""
        valid_moves = []
        directions = [UP, DOWN, LEFT, RIGHT]
        
        for direction in directions:
            new_x = x + direction[0] * TILE_SIZE
            new_y = y + direction[1] * TILE_SIZE
            if not self.is_wall_or_ghost_house(new_x, new_y):
                valid_moves.append(direction)
        
        return valid_moves
    
    def get_valid_moves_for_ghost(self, x, y):
        """Get list of valid directions for ghosts (cannot enter ghost house)"""
        valid_moves = []
        directions = [UP, DOWN, LEFT, RIGHT]
        
        for direction in directions:
            new_x = x + direction[0] * TILE_SIZE
            new_y = y + direction[1] * TILE_SIZE
            # Ghosts cannot enter walls or ghost house
            if not self.is_wall_or_ghost_house(new_x, new_y):
                valid_moves.append(direction)
        
        return valid_moves
