import pygame
import random
from collections import deque
from constants import *

class Ghost:
    def __init__(self, x, y, color, name):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.color = color
        self.name = name
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.speed = GHOST_SPEED
        self.scared = False
        self.scared_timer = 0
        self.radius = TILE_SIZE // 2 - 2
        # Check if ghost starts in house
        self.in_house = (13 * TILE_SIZE <= y <= 16 * TILE_SIZE)
        # Immunity status for ghost (after being eaten and respawning)
        self.respawn_immunity = 0
        
    def update(self, maze, player_pos):
        """Update ghost's position and state"""
        # Decrease immunity timer if ghost has respawn immunity
        if self.respawn_immunity > 0:
            self.respawn_immunity -= 1
        
        # If ghost is in house, move upwards
        if self.in_house:
            self.direction = UP
            self.y -= self.speed
            
            # Check if ghost has exited the house
            if self.y <= 11.5 * TILE_SIZE:
                self.in_house = False
                self.y = 11.5 * TILE_SIZE  # Exit position
                self.direction = random.choice([LEFT, RIGHT])
            return
        
        # Update scared timer
        if self.scared_timer > 0:
            self.scared_timer -= 1
            if self.scared_timer == 0:
                self.scared = False
                self.speed = GHOST_SPEED
        
        # If ghost has respawn immunity and not scared, ensure speed is normal
        if self.respawn_immunity > 0 and not self.scared:
            self.speed = GHOST_SPEED
        
        # Grid alignment for smoother movement
        grid_x = int(self.x // TILE_SIZE)
        grid_y = int(self.y // TILE_SIZE)
        center_x = (grid_x + 0.5) * TILE_SIZE
        center_y = (grid_y + 0.5) * TILE_SIZE
        aligned = abs(self.x - center_x) < 5 and abs(self.y - center_y) < 5
        
        # When aligned to grid, get valid moves and choose direction
        if aligned:
            valid_moves = maze.get_valid_moves_for_ghost(self.x, self.y)
            
            if valid_moves:
                # Remove opposite direction to prevent immediate reversals
                opposite = (-self.direction[0], -self.direction[1])
                if opposite in valid_moves and len(valid_moves) > 1:
                    valid_moves.remove(opposite)
                
                # Choose direction based on behavior
                if self.scared:
                    # Run away from player
                    self.direction = self.choose_scared_direction(valid_moves, player_pos)
                else:
                    # Use BFS to find shortest path to target
                    self.direction = self.choose_chase_direction(valid_moves, player_pos, maze)
            
        # Calculate new position
        new_x = self.x + self.direction[0] * self.speed
        new_y = self.y + self.direction[1] * self.speed
        
        # Ghosts cannot enter walls OR ghost house (cannot return after leaving)
        if not maze.is_wall_or_ghost_house(new_x, new_y):
            self.x = new_x
            self.y = new_y
        
        # Teleport tunnels - wrapping on screen edges
        teleport_y = 14.5 * TILE_SIZE
        in_teleport_row = abs(self.y - teleport_y) < TILE_SIZE // 2
        
        if in_teleport_row:
            # Teleport left side (x < 1 tile)
            if self.x < 1 * TILE_SIZE and self.direction == LEFT:
                self.x = 26.5 * TILE_SIZE  # Move to right side
            # Teleport right side (x > 26 tiles)
            elif self.x > 26 * TILE_SIZE and self.direction == RIGHT:
                self.x = 0.5 * TILE_SIZE  # Move to left side
    
    def find_direction_bfs(self, maze, target_pos):
        """Find first-step direction to target using BFS"""
        # Start: Current position
        start = (int(self.x // TILE_SIZE), int(self.y // TILE_SIZE))
        # Goal: Pac-Man's position
        goal = (int(target_pos[0] // TILE_SIZE), int(target_pos[1] // TILE_SIZE))

        # If already at target, no extra step
        if start == goal:
            return None

        # Start BFS
        q = deque()
        q.append(start)
        parent = {start: None}

        directions = [UP, DOWN, LEFT, RIGHT]

        while q:
            # Pop current node from queue
            current = q.popleft()
            # If goal reached, break loop
            if current == goal:
                break
            
            # Check neighboring nodes
            for d in directions:
                nx = current[0] + d[0]
                ny = current[1] + d[1]

                # Boundary checks
                if nx < 0 or ny < 0 or nx >= MAZE_WIDTH or ny >= MAZE_HEIGHT:
                    continue
                
                # Check if already visited
                if (nx, ny) in parent:
                    continue

                # Check passability for ghosts (no wall, no ghost house)
                check_x = nx * TILE_SIZE
                check_y = ny * TILE_SIZE
                if maze.is_wall_or_ghost_house(check_x, check_y):
                    continue
                
                # Mark the valid neighbor as discovered and add to queue
                parent[(nx, ny)] = current
                q.append((nx, ny))

        # If goal not reachable, return None
        if goal not in parent:
            return None

        # Reconstruct path: walk back from goal to start to find first step
        node = goal
        prev = parent[node]
        while prev is not None and prev != start:
            node = prev
            prev = parent[node]

        # Calculate direction of first step
        dx = node[0] - start[0]
        dy = node[1] - start[1]
        if (dx, dy) == (0, -1):
            return UP
        if (dx, dy) == (0, 1):
            return DOWN
        if (dx, dy) == (-1, 0):
            return LEFT
        if (dx, dy) == (1, 0):
            return RIGHT

        return None

    def choose_chase_direction(self, valid_moves, player_pos, maze):
        """
        Choose direction using BFS to reach the target.
        """
        if not valid_moves:
            return self.direction

        # Determine target based on ghost personality
        if self.name == "Blinky":
            target = player_pos
        elif self.name == "Pinky":
            target = (player_pos[0] + 4 * TILE_SIZE, player_pos[1])
        elif self.name == "Inky":
            target = (player_pos[0] + 2 * TILE_SIZE, player_pos[1] + 2 * TILE_SIZE)
        else:
            target = player_pos

        bfs_dir = self.find_direction_bfs(maze, target)
        if bfs_dir and bfs_dir in valid_moves:
            return bfs_dir
        
        # If BFS direction not found; since some ghosts try to get ahead of the target,
        # the target point might be a wall etc., so BFS can return None.
        # In this case, choose the closest direction.
        if self.name == "Blinky":  # Direct chase
            return self.get_closest_direction(valid_moves, player_pos)
        elif self.name == "Pinky":  # Try to get ahead
            target = (player_pos[0] + 4 * TILE_SIZE, player_pos[1])
            return self.get_closest_direction(valid_moves, target)
        elif self.name == "Inky":  # Ambush behavior
            target = (player_pos[0] + 2 * TILE_SIZE, player_pos[1] + 2 * TILE_SIZE)
            return self.get_closest_direction(valid_moves, target)
        else:  # Clyde - random/patrol
            if self.distance_to(player_pos) < 8 * TILE_SIZE:
                return self.get_farthest_direction(valid_moves, player_pos)
            else:
                return random.choice(valid_moves)
    
    def choose_scared_direction(self, valid_moves, player_pos):
        """ Choose direction to avoid player when ghost is scared """
        if not valid_moves:
            return self.direction
        return self.get_farthest_direction(valid_moves, player_pos)
    
    def get_closest_direction(self, valid_moves, target):
        """Get the direction closest to the target"""
        best_direction = valid_moves[0]
        best_distance = float('inf')
        
        for direction in valid_moves:
            new_x = self.x + direction[0] * TILE_SIZE
            new_y = self.y + direction[1] * TILE_SIZE
            distance = ((new_x - target[0]) ** 2 + (new_y - target[1]) ** 2) ** 0.5
            
            if distance < best_distance:
                best_distance = distance
                best_direction = direction
        
        return best_direction
    
    def get_farthest_direction(self, valid_moves, target):
        """Get the direction farthest from the target"""
        best_direction = valid_moves[0]
        best_distance = 0
        
        for direction in valid_moves:
            new_x = self.x + direction[0] * TILE_SIZE
            new_y = self.y + direction[1] * TILE_SIZE
            distance = ((new_x - target[0]) ** 2 + (new_y - target[1]) ** 2) ** 0.5
            
            if distance > best_distance:
                best_distance = distance
                best_direction = direction
        
        return best_direction
    
    def distance_to(self, target):
        """Calculate distance to the target"""
        return ((self.x - target[0]) ** 2 + (self.y - target[1]) ** 2) ** 0.5
    
    
    def activate_scared_mode(self):
        """Activate scared mode when power pellet is eaten"""
        # Activate scared mode when power pellet is eaten
        self.scared = True
        self.scared_timer = POWER_PELLET_DURATION
        self.speed = SCARED_GHOST_SPEED
        # If the ghost has immunity, remove it (scared ghosts can be eaten)
        if self.respawn_immunity > 0:
            self.respawn_immunity = 0
    
    def reset(self):
        """Reset ghost to the center of the ghost house when eaten by the player"""
        # Reset to the center of the ghost house when eaten
        self.x = 13.5 * TILE_SIZE  # Center X coordinate of the ghost house
        self.y = 14.5 * TILE_SIZE  # Center Y coordinate of the ghost house
        self.scared = False
        self.scared_timer = 0
        self.speed = GHOST_SPEED
        self.direction = UP  # Face up to exit the house
        self.in_house = True  # Mark as in the house
        # Give 5 seconds (300 frames) of immunity after respawning
        self.respawn_immunity = 300
    
    def reset_to_start(self):
        """Reset ghosts to the starting position (when player loses a life)"""
        # Return to starting position
        self.x = self.start_x
        self.y = self.start_y
        self.scared = False
        self.scared_timer = 0
        self.speed = GHOST_SPEED
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        # Check if starting position is inside the house
        self.in_house = (13 * TILE_SIZE <= self.start_y <= 16 * TILE_SIZE)
        # No immunity at the start
        self.respawn_immunity = 0
    
    def release_from_house(self):
        """Trigger release from the ghost house"""
        if self.in_house:
            self.in_house = False
            # Move to exit position (center of the tile)
            self.y = 11.5 * TILE_SIZE
            self.direction = random.choice([LEFT, RIGHT])
    
    def collides_with(self, player):
        """Check collision with player - more forgiving collision detection"""
        distance = ((self.x - player.x) ** 2 + (self.y - player.y) ** 2) ** 0.5
        # Increased collision radius for better detection
        collision_distance = TILE_SIZE * 0.7  # Approximately 21 pixels for 30px tiles
        return distance < collision_distance
    
    def can_be_eaten(self):
        """Check if the ghost can be eaten by the player"""
        # Ghost can be eaten only if scared AND has no respawn immunity
        return self.scared and self.respawn_immunity == 0
    
    def draw_ghost(self, screen, offset_y):
        """Draw the ghost with Y-axis offset"""
        center = (int(self.x), int(self.y + offset_y))
        
        # Choose color (blue when scared, normal color otherwise)
        if self.scared:
            color = DARK_BLUE  # Scared mode: blue and edible
        else:
            color = self.color  # Normal color
        
        # Draw ghost body (simple circle with wavy bottom)
        pygame.draw.circle(screen, color, center, self.radius)
        
        # Draw eyes (white circles with black pupils)
        eye_offset = self.radius // 3
        eye_radius = self.radius // 4
        pupil_radius = eye_radius // 2
        
        # Left eye
        left_eye = (center[0] - eye_offset, center[1] - eye_offset)
        pygame.draw.circle(screen, WHITE, left_eye, eye_radius)
        pygame.draw.circle(screen, BLACK, left_eye, pupil_radius)
        
        # Right eye
        right_eye = (center[0] + eye_offset, center[1] - eye_offset)
        pygame.draw.circle(screen, WHITE, right_eye, eye_radius)
        pygame.draw.circle(screen, BLACK, right_eye, pupil_radius)
        
        # Draw wavy bottom
        points = []
        for i in range(5):
            x = center[0] - self.radius + i * (self.radius // 2)
            y = center[1] + self.radius if i % 2 == 0 else center[1] + self.radius - 5
            points.append((x, y))
        if len(points) > 1:
            pygame.draw.lines(screen, color, False, points, 3)