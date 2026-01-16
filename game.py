import pygame
import os
import time
from datetime import datetime
from constants import *
from maze import Maze
from player import Player
from ghost import Ghost
from ai_agent import AIAgent

class Game:
    def __init__(self):
        pygame.init()
        
        # Screen size settings
        self.display_width = SCREEN_WIDTH
        self.display_height = SCREEN_HEIGHT
        
        # Make the window resizable
        self.screen = pygame.display.set_mode(
            (self.display_width, self.display_height), 
            pygame.RESIZABLE
        )
        pygame.display.set_caption("Pac-Man Game")
        self.clock = pygame.time.Clock()
        
        # Scaling settings
        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        
        # Game surface
        self.game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    
        # Fonts
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Game state
        self.state = STATE_MENU
        self.mode = None  # AI or Player mode
        
        # Game objects
        self.maze = None
        self.player = None
        self.ghosts = []
        self.ai_agent = None
        
        # Game variables
        self.score = 0
        self.start_time = None
        self.game_time = 0
        self.power_mode = False
        self.power_timer = 0
        self.lives = 3
        self.game_over_wait_timer = 0
        
        # Load sounds
        self.load_sounds()
    
    def load_sounds(self):
        """Load sound files"""
        sounds_dir = os.path.join(os.path.dirname(__file__), "sounds")
        def load(name):
            path = os.path.join(sounds_dir, name)
            try:
                return pygame.mixer.Sound(path)
            except Exception:
                return None

        self.sounds = {
            MUSIC_GAME: load("start-music.ogg"),
            MUSIC_EAT: load("eat-sound.ogg"),
            MUSIC_FAIL: load("fail-music.ogg"),
        }

        # Set sound volumes
        if self.sounds.get(MUSIC_EAT):
            self.sounds[MUSIC_EAT].set_volume(0.3)
        if self.sounds.get(MUSIC_GAME):
            self.sounds[MUSIC_GAME].set_volume(0.8)
        
    
    def play_sound(self, sound_name, loop=False):
        """Play the given sound"""
        if self.sounds.get(sound_name):
            try:
                if loop:
                    self.sounds[sound_name].play(loops=-1)
                else:
                    self.sounds[sound_name].play()
            except:
                pass

    def stop_sound(self, sound_name):
        """Stop the playing sound"""
        if self.sounds.get(sound_name):
            try:
                self.sounds[sound_name].stop()
            except:
                pass
    
    def init_game(self, mode):
        """Initialize game objects"""
        self.mode = mode
        self.maze = Maze()
        
        # Place Pac-Man at starting position (tile center)
        self.player = Player(13.5 * TILE_SIZE, 23.5 * TILE_SIZE)
        
        # Initialize ghosts
        self.ghosts = [
            Ghost(13.5 * TILE_SIZE, 11.5 * TILE_SIZE, RED, "Blinky"),     # Start outside
            Ghost(11.5 * TILE_SIZE, 11.5 * TILE_SIZE, PINK, "Pinky"),    # Start outside
            Ghost(13.5 * TILE_SIZE, 14.5 * TILE_SIZE, CYAN, "Inky"),     # Start in house
            Ghost(15.5 * TILE_SIZE, 11.5 * TILE_SIZE, ORANGE, "Clyde")   # Start outside
        ]
        
        # If AI mode, initialize AI agent
        if mode == MENU_AI:
            self.ai_agent = AIAgent()
        
        # Reset game variables
        self.score = 0
        self.start_time = time.time()
        self.game_time = 0
        self.power_mode = False
        self.power_timer = 0
        self.lives = 3
        self.state = STATE_PLAYING
        
        # Play game music
        self.load_sounds()
        self.play_sound(MUSIC_GAME, loop=True)
    
    def handle_menu_events(self, event):
        """Handle menu events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.init_game(MENU_PLAYER)
            elif event.key == pygame.K_2:
                self.init_game(MENU_AI)
    
    def handle_player_events(self, event):
        """Handle player inputs"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.player.set_direction(UP)
            elif event.key == pygame.K_DOWN:
                self.player.set_direction(DOWN)
            elif event.key == pygame.K_LEFT:
                self.player.set_direction(LEFT)
            elif event.key == pygame.K_RIGHT:
                self.player.set_direction(RIGHT)
            elif event.key == pygame.K_ESCAPE:
                # Save score before returning to menu
                self.save_results()
                self.state = STATE_MENU
    
    def update_game(self):
        """Update game state"""
        if self.state != STATE_PLAYING:
            return
        
        # Update game time
        self.game_time = time.time() - self.start_time
        
        # AI control
        if self.mode == MENU_AI and self.ai_agent:
            direction = self.ai_agent.choose_direction(
                (self.player.x, self.player.y),
                self.player.direction,
                self.maze,
                self.ghosts,
                self.power_mode
            )
            self.player.set_direction(direction)
        
        # Update player
        self.player.update(self.maze)
        
        # Dot collection check
        points, is_power = self.maze.eat_dot(self.player.x, self.player.y)
        if points > 0:
            self.score += points
            self.play_sound(MUSIC_EAT)
            
            if is_power:
                self.power_mode = True
                self.power_timer = POWER_PELLET_DURATION
                self.player.set_power_mode(True)  # Speed up Pac-Man
                self.play_sound('power')
                # When power pellet is eaten, set ghosts to scared mode
                for ghost in self.ghosts:
                    ghost.activate_scared_mode()
        
        # Update power mode
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer == 0:
                self.power_mode = False
                self.player.set_power_mode(False)  # Reset speed
        
        # Update ghosts and handle collisions
        for ghost in self.ghosts:
            ghost.update(self.maze, (self.player.x, self.player.y))
            
            # Collision check
            if ghost.collides_with(self.player):
                if ghost.can_be_eaten():
                    # Ghost is scared and can be eaten
                    self.score += GHOST_POINTS
                    ghost.reset()
                elif not ghost.scared:
                    # Ghost is not scared, so it can hurt the player
                    self.lives -= 1
                    if self.lives <= 0:
                        self.state = STATE_GAME_OVER_WAIT
                        self.stop_sound(MUSIC_GAME)
                        self.play_sound(MUSIC_FAIL)
                        self.game_over_wait_timer = time.time()
                        self.save_results()
                    else:
                        # Reset player and ghosts to starting positions
                        self.player.x = 13.5 * TILE_SIZE
                        self.player.y = 23.5 * TILE_SIZE
                        self.player.direction = RIGHT
                        
                        # Reset power mode
                        self.power_mode = False
                        self.power_timer = 0
                        self.player.set_power_mode(False)
                        
                        # Reset ghosts to their starting positions
                        for g in self.ghosts:
                            g.reset_to_start()
        
        # Check win condition
        if self.maze.is_complete():
            self.state = STATE_WIN
            self.save_results()
    
    def draw_menu(self):
        """Draw main menu"""
        self.game_surface.fill(BLACK)
        
        # Title
        title = self.font.render("PAC-MAN GAME", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.game_surface.blit(title, title_rect)
        
        # Options
        option1 = self.font.render("1 - Player Mode", True, WHITE)
        option1_rect = option1.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.game_surface.blit(option1, option1_rect)
        
        option2 = self.font.render("2 - AI Mode (PAES)", True, WHITE)
        option2_rect = option2.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.game_surface.blit(option2, option2_rect)
        
        # Instructions
        info = self.small_font.render("Press 1 or 2 to start", True, CYAN)
        info_rect = info.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.game_surface.blit(info, info_rect)
        
        esc_info = self.small_font.render("Press ESC to exit", True, WHITE)
        esc_rect = esc_info.get_rect(center=(SCREEN_WIDTH // 2, 550))
        self.game_surface.blit(esc_info, esc_rect)
    
    def draw_game(self):
        """Draw game screen"""
        self.game_surface.fill(BLACK)
        
        # Draw top HUD
        self.draw_hud()
        
        # Offset for maze
        offset_y = 100
        
        # Draw maze with offset
        self.maze.draw_maze(self.game_surface, offset_y)
        
        # Draw player with offset
        self.player.draw_pacman(self.game_surface, offset_y)
        
        # Draw ghosts with offset
        for ghost in self.ghosts:
            ghost.draw_ghost(self.game_surface, offset_y)
    
    def draw_hud(self):
        """Draw heads-up display"""
        # Background
        pygame.draw.rect(self.game_surface, (20, 20, 50), (0, 0, SCREEN_WIDTH, 100))
        
        # Score
        score_text = self.font.render(f"Score: {self.score}", True, YELLOW)
        self.game_surface.blit(score_text, (20, 10))
        
        # Time
        time_text = self.small_font.render(f"Time: {int(self.game_time)}s", True, WHITE)
        self.game_surface.blit(time_text, (20, 55))
        
        # Lives
        lives_text = self.small_font.render("Lives:", True, WHITE)
        self.game_surface.blit(lives_text, (SCREEN_WIDTH // 2 - 80, 20))
        for i in range(self.lives):
            pygame.draw.circle(self.game_surface, YELLOW, 
                             (SCREEN_WIDTH // 2 + i * 30, 35), 10)
        
        # Mode indicator
        mode_text = "Player" if self.mode == MENU_PLAYER else "AI (PAES)"
        mode_render = self.small_font.render(f"Mode: {mode_text}", True, CYAN)
        self.game_surface.blit(mode_render, (SCREEN_WIDTH - 180, 20))
        
        # Power mode indicator
        if self.power_mode:
            power_text = self.font.render("POWER MODE!", True, RED)
            self.game_surface.blit(power_text, (SCREEN_WIDTH - 250, 55))
    
    def draw_game_over(self):
        """Draw game over screen"""
        self.game_surface.fill(BLACK)
        
        # Game Over text
        game_over = self.font.render("GAME OVER", True, RED)
        game_over_rect = game_over.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.game_surface.blit(game_over, game_over_rect)
        
        # Skor
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.game_surface.blit(score_text, score_rect)
        
        # Zaman
        time_text = self.font.render(f"Time: {int(self.game_time)}s", True, WHITE)
        time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.game_surface.blit(time_text, time_rect)
        
        # Return to menu
        back_text = self.small_font.render("Press ESC for menu", True, CYAN)
        back_rect = back_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.game_surface.blit(back_text, back_rect)
    
    def draw_win(self):
        """Draw win screen"""
        self.game_surface.fill(BLACK)
        
        # Win text
        win_text = self.font.render("YOU WIN!", True, YELLOW)
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.game_surface.blit(win_text, win_rect)
        
        # Skor
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.game_surface.blit(score_text, score_rect)
        
        # Zaman
        time_text = self.font.render(f"Time: {int(self.game_time)}s", True, WHITE)
        time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.game_surface.blit(time_text, time_rect)
        
        # Return to menu
        back_text = self.small_font.render("Press ESC for menu", True, CYAN)
        back_rect = back_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.game_surface.blit(back_text, back_rect)
    
    def save_results(self):
        """Save game results to file"""
        try:
            mode_name = "Player" if self.mode == MENU_PLAYER else "AI"
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Determine game result status
            if self.state == STATE_WIN:
                result_status = "WIN"
            elif self.state == STATE_GAME_OVER:
                result_status = "GAME OVER"
            else:  
                result_status = "EXITED (ESC)"
            
            result = f"{timestamp} | Mode: {mode_name} | Score: {self.score} | Time: {int(self.game_time)}s | Result: {result_status}\n"

            results_path = os.path.join(os.path.dirname(__file__), "game_results.txt")
            with open(results_path, "a", encoding="utf-8") as f:
                f.write(result)
        except Exception as e:
            print(f"Error saving results: {e}")
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    # Update display dimensions when window is resized
                    self.display_width = event.w
                    self.display_height = event.h
                    self.screen = pygame.display.set_mode(
                        (self.display_width, self.display_height),
                        pygame.RESIZABLE
                    )
                    # Recalculate scaling factors
                    scale_x = self.display_width / SCREEN_WIDTH
                    scale_y = self.display_height / SCREEN_HEIGHT
                    self.scale = min(scale_x, scale_y)
                    self.offset_x = (self.display_width - SCREEN_WIDTH * self.scale) // 2
                    self.offset_y = (self.display_height - SCREEN_HEIGHT * self.scale) // 2
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    # If game finished, return to menu
                    if self.state in [STATE_GAME_OVER, STATE_WIN]:
                        self.state = STATE_MENU
                    elif self.state == STATE_MENU:
                        # Exit if in menu
                        running = False
                    elif self.state == STATE_PLAYING:
                        # Save score before returning to menu while playing
                        self.save_results()
                        self.state = STATE_MENU

                # If in menu, handle menu events
                if self.state == STATE_MENU:
                    self.handle_menu_events(event)
                elif self.state == STATE_PLAYING and self.mode == MENU_PLAYER:
                    # If in player mode, handle player events
                    self.handle_player_events(event)
            
            # Update game state
            if self.state == STATE_PLAYING:
                self.update_game()
            
            # Ekranı çiz
            if self.state == STATE_MENU:
                self.draw_menu()
                pygame.mixer.stop()  # Stop all sounds in menu
            elif self.state == STATE_PLAYING:
                self.draw_game()
            elif self.state == STATE_GAME_OVER:
                self.draw_game_over()
            elif self.state == STATE_WIN:
                self.draw_win()
            elif self.state == STATE_GAME_OVER_WAIT:
                # Freeze screen while Game Over music plays
                self.draw_game()
                # Wait for fail music duration
                fail_music_duration = self.sounds[MUSIC_FAIL].get_length()
                if time.time() - self.game_over_wait_timer >= fail_music_duration:
                    # Transition to game over screen after duration
                    self.state = STATE_GAME_OVER
            
            # Draw scaled screen to main window
            self.screen.fill(BLACK)
            scaled_surface = pygame.transform.scale(
                self.game_surface, 
                (int(SCREEN_WIDTH * self.scale), int(SCREEN_HEIGHT * self.scale))
            )
            self.screen.blit(scaled_surface, (self.offset_x, self.offset_y))
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
