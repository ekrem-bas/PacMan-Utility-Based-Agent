import pygame
from constants import *
from maze import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.direction = RIGHT
        self.last_direction = RIGHT 
        self.next_direction = RIGHT
        self.speed = PACMAN_SPEED
        self.radius = TILE_SIZE // 2 - 2
        self.mouth_angle = 0
        self.mouth_opening = True
        self.animation_counter = 0
        self.powered_up = False  # Power mode flag
        
    def set_power_mode(self, powered):
        """Set power mode and update speed"""
        self.powered_up = powered
        if powered:
            self.speed = PACMAN_POWER_SPEED
        else:
            self.speed = PACMAN_SPEED
            
    def update(self, maze):
        """Update player position with proper grid alignment"""
        # Get current grid position
        grid_x = int(self.x // TILE_SIZE)
        grid_y = int(self.y // TILE_SIZE)
        
        # Calculate center of current tile
        center_x = (grid_x + 0.5) * TILE_SIZE
        center_y = (grid_y + 0.5) * TILE_SIZE
        
        # Check if close enough to center to change direction
        aligned = abs(self.x - center_x) < 8 and abs(self.y - center_y) < 8
        
        # Test next direction
        if aligned and self.next_direction != self.direction:
            test_x = center_x + self.next_direction[0] * TILE_SIZE
            test_y = center_y + self.next_direction[1] * TILE_SIZE
            
            # Change direction if not wall or ghost house
            if not maze.is_wall_or_ghost_house(test_x, test_y):
                self.x = center_x
                self.y = center_y
                self.direction = self.next_direction

        # If stopped, i.e., stuck on a wall, align to center and update animation
        if self.direction == (0, 0):
            # Align if far from center
            if abs(self.x - center_x) > 1 or abs(self.y - center_y) > 1:
                self.x = center_x
                self.y = center_y
            # Update animation and handle teleport
            self.animate_mouth()
            self.handle_teleport()
            return
        
        # Get valid moves from center of current tile
        valid_moves = maze.get_valid_moves(center_x, center_y)

        if self.direction == (0, 0):
            # If stopped — nothing to move. Pass
            pass
        elif self.direction in valid_moves:
            # Next tile is walkable -> try to move normally
            test_move_x = self.x + self.direction[0] * self.speed
            test_move_y = self.y + self.direction[1] * self.speed
            # Move if not wall or ghost house
            if not maze.is_wall_or_ghost_house(test_move_x, test_move_y):
                self.x = test_move_x
                self.y = test_move_y
                self.last_direction = self.direction
            else:
                # Our tile is blocked by the direction -> move to tile edge and stop
                self.x = center_x
                self.y = center_y
                self.direction = (0, 0)
        else:
            # Next tile is blocked -> move to tile edge and stop
            dx, dy = self.direction # Current direction
            if dx > 0:  # Moving right
                # Calculate target x coordinate
                target_x = (grid_x + 1) * TILE_SIZE - self.radius - 1
                # Move towards target
                # If Pac-Man's speed would overshoot the target,
                # limit it to prevent going inside the wall
                self.x = min(self.x + self.speed, target_x)
                # Stop if target reached
                if self.x >= target_x:
                    self.direction = (0, 0)
            elif dx < 0:  # Moving left
                target_x = grid_x * TILE_SIZE + self.radius + 1
                self.x = max(self.x - self.speed, target_x)
                if self.x <= target_x:
                    self.direction = (0, 0)
            elif dy > 0:  # Moving down
                target_y = (grid_y + 1) * TILE_SIZE - self.radius - 1
                self.y = min(self.y + self.speed, target_y)
                if self.y >= target_y:
                    self.direction = (0, 0)
            elif dy < 0:  # Moving up
                target_y = grid_y * TILE_SIZE + self.radius + 1
                self.y = max(self.y - self.speed, target_y)
                if self.y <= target_y:
                    self.direction = (0, 0)
        
        self.animate_mouth()
        self.handle_teleport()
    
    def animate_mouth(self):
        """Animate Pac-Man's mouth"""
        self.animation_counter += 1
        if self.animation_counter >= 3:
            self.animation_counter = 0
            if self.mouth_opening:
                self.mouth_angle += 5
                if self.mouth_angle >= 45:
                    self.mouth_opening = False
            else:
                self.mouth_angle -= 5
                if self.mouth_angle <= 0:
                    self.mouth_opening = True
    
    def handle_teleport(self):
        """Handle teleport at screen edges"""
        teleport_y = 14.5 * TILE_SIZE
        in_teleport_row = abs(self.y - teleport_y) < TILE_SIZE // 2
        
        if in_teleport_row:
            if self.x < 1 * TILE_SIZE and self.direction == LEFT:
                self.x = 26.5 * TILE_SIZE
            elif self.x > 26 * TILE_SIZE and self.direction == RIGHT:
                self.x = 0.5 * TILE_SIZE
    
    
    def set_direction(self, direction):
        """Set next direction for player"""
        self.next_direction = direction
    
    def get_grid_pos(self):
        """Get grid position"""
        return (int(self.x // TILE_SIZE), int(self.y // TILE_SIZE))
    
    def draw_pacman(self, screen, offset_y):
        """Draw Pac-Man"""
        import math
        center = (int(self.x), int(self.y + offset_y))

        draw_dir = self.direction if self.direction != (0, 0) else self.last_direction
        if draw_dir == RIGHT:
            center_angle = 0
        elif draw_dir == LEFT:
            center_angle = 180
        elif draw_dir == UP:
            center_angle = 270
        else:  # DOWN
            center_angle = 90

        # Draw full yellow body first
        pygame.draw.circle(screen, YELLOW, center, self.radius)

        if self.mouth_angle <= 0:
            return

        mouth_radius = self.radius + 2
        start_angle = center_angle - self.mouth_angle
        end_angle = center_angle + self.mouth_angle

        points = [center]
        for angle in range(int(start_angle), int(end_angle) + 1):
            angle_rad = math.radians(angle)
            x = center[0] + mouth_radius * math.cos(angle_rad)
            y = center[1] + mouth_radius * math.sin(angle_rad)
            points.append((x, y))
        points.append(center)

        pygame.draw.polygon(screen, BLACK, points)