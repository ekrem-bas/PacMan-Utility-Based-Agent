import random
from constants import *
import maze

class AIAgent:
    
    def __init__(self):
        self.name = "PAES AI"
        
        # Memory: track recent positions and directions
        # To avoid Pac-Man getting stuck
        self.last_positions = []
        self.stuck_counter = 0
        self.last_direction = None
        self.direction_history = []  
        
        # Weights: set importance of different factors
        # Higher value = more important
        self.weights = {
            'dot_distance': 25.0,       # Give high priority to dots
            'ghost_distance': 12.0,     # Avoid ghosts
            'power_pellet': 6.0,        # Strong attraction to power pellets
            'scared_ghost': 18.0,       # Chase scared ghosts
            'safe_path': 2.0,           # Prefer safe paths
            'corners': 4.0,             # Try to avoid corners
            'continuation': 6.0         # Prefer to continue in the same direction
        }
    
    def calculate_utility(self, position, direction, maze, ghosts, power_mode):
        """Utility calculation function"""
        utility = 0
        
        # Compute next position
        next_x = position[0] + direction[0] * TILE_SIZE
        next_y = position[1] + direction[1] * TILE_SIZE
        
        # Check if move is valid
        if maze.is_wall_or_ghost_house(next_x, next_y):
            return float('-inf')
        
        # 1. Distance to collectibles (power or regular dots)
        nearest_dot_dist = self.find_nearest_collectible(next_x, next_y, maze)
        if nearest_dot_dist > 0:
            # Give high priority to nearby dots but also some value to distant ones
            utility += self.weights['dot_distance'] * (200.0 / (nearest_dot_dist + 1.0))
        
        # 2. Distance to ghosts
        for ghost in ghosts:
            ghost_dist = ((next_x - ghost.x) ** 2 + (next_y - ghost.y) ** 2) ** 0.5
            
            if ghost.scared:
                # Chase scared ghosts aggressively
                if ghost_dist < 8 * TILE_SIZE:  
                    utility += self.weights['scared_ghost'] * (200 / (ghost_dist + 1))
            else:
                # Avoid ghosts
                if ghost_dist < 7 * TILE_SIZE: 
                    danger = 1 / (ghost_dist + 1)
                    # If ghosts are very close, increase danger significantly
                    if ghost_dist < 3 * TILE_SIZE:
                        danger = danger * 10
                    # Negative Utility: Moving to this position is dangerous
                    utility -= self.weights['ghost_distance'] * danger * 100
        
        # 3. Distance to power pellets
        if not power_mode:
            power_pellet_dist = self.find_nearest_power_pellet(next_x, next_y, maze)
            if power_pellet_dist > 0:
                if power_pellet_dist < 2 * TILE_SIZE:
                    # Too close to power pellet, give big bonus
                    utility += self.weights['power_pellet'] * 200
                elif power_pellet_dist < 15 * TILE_SIZE:
                    # If at a normal distance, increase utility to move towards it
                    utility += self.weights['power_pellet'] * (300 / (power_pellet_dist + 1))
        
        # 4. Safe path bonus (multiple escape routes)
        valid_moves = maze.get_valid_moves(next_x, next_y)
        utility += self.weights['safe_path'] * len(valid_moves)
        
        # 5. Avoid getting stuck in corners
        if len(valid_moves) <= 1:
            utility -= self.weights['corners'] * 50 
        
        # 6. Continuation bonus to reduce indecision
        if self.last_direction and direction == self.last_direction:
            utility += self.weights['continuation'] * 2
        
        return utility
    
    def choose_direction(self, player_pos, current_direction, maze, ghosts, power_mode):
        """Choose a new direction"""
        x, y = player_pos
        
        # Update memory: track recent positions
        self.last_positions.append((x, y))
        if len(self.last_positions) > 10:
            self.last_positions.pop(0)
        
        # Update direction history
        self.direction_history.append(current_direction)
        if len(self.direction_history) > 20:
            self.direction_history.pop(0)
        
        # Stuck detection: check if repeating same positions
        if len(self.last_positions) >= 6: # At least 6 positions for analysis
            recent_positions = self.last_positions[-6:]
            unique_positions = len(set(recent_positions)) # Number of unique positions in last 6
            if unique_positions <= 2:  # If oscillating between 2 positions, considered stuck
                self.stuck_counter += 1
            else:
                # If moving, decrease stuck counter
                self.stuck_counter = max(0, self.stuck_counter - 1)
        
        # Get all valid directions
        valid_directions = maze.get_valid_moves(x, y)
        
        # If no valid directions, keep current direction
        if not valid_directions:
            return current_direction
        
        # If stuck, consider allowing reverse
        opposite = (-current_direction[0], -current_direction[1])
        should_allow_opposite = False
        
        # If stuck, allow reversing
        if self.stuck_counter > 5:
            should_allow_opposite = True
            self.stuck_counter = 0  # Reset stuck counter
        
        # If a ghost is very close, allow reverse
        for ghost in ghosts:
            if not ghost.scared:
                # Check if ghost is ahead in current direction
                ahead_x = x + current_direction[0] * TILE_SIZE * 3
                ahead_y = y + current_direction[1] * TILE_SIZE * 3
                ghost_ahead_dist = ((ahead_x - ghost.x) ** 2 + (ahead_y - ghost.y) ** 2) ** 0.5
                if ghost_ahead_dist < 2 * TILE_SIZE:  # Ghost is very close
                    # Allow reversing
                    should_allow_opposite = True
                    break
        
        # If reverse not allowed, remove opposite from valid directions
        # This prevents Pac-Man from oscillating back and forth
        if not should_allow_opposite and opposite in valid_directions and len(valid_directions) > 1:
            valid_directions.remove(opposite)
        
        # Compute utility for each direction and pick the best
        best_direction = current_direction
        best_utility = float('-inf')
        
        # Evaluate utility for each valid direction
        for direction in valid_directions:
            utility = self.calculate_utility((x, y), direction, maze, ghosts, power_mode)
            
            if utility > best_utility:
                best_utility = utility
                best_direction = direction
        
        # Store the chosen direction in memory
        self.last_direction = best_direction
        return best_direction
    
    def find_nearest_collectible(self, x, y, maze):
        """Find distance to nearest dot or power pellet"""
        min_distance = float('inf')
        
        for row_idx, row in enumerate(maze.layout):
            for col_idx, cell in enumerate(row):
                if cell == 2 or cell == 3:  # Dot or power pellet
                    cell_x = col_idx * TILE_SIZE + TILE_SIZE // 2
                    cell_y = row_idx * TILE_SIZE + TILE_SIZE // 2
                    distance = ((x - cell_x) ** 2 + (y - cell_y) ** 2) ** 0.5
                    min_distance = min(min_distance, distance)
        
        return min_distance if min_distance != float('inf') else 0
    
    def find_nearest_power_pellet(self, x, y, maze):
        """Find distance to nearest power pellet"""
        min_distance = float('inf')
        
        for row_idx, row in enumerate(maze.layout):
            for col_idx, cell in enumerate(row):
                if cell == 3:  # Power pellet
                    cell_x = col_idx * TILE_SIZE + TILE_SIZE // 2
                    cell_y = row_idx * TILE_SIZE + TILE_SIZE // 2
                    distance = ((x - cell_x) ** 2 + (y - cell_y) ** 2) ** 0.5
                    min_distance = min(min_distance, distance)
        
        return min_distance if min_distance != float('inf') else 0