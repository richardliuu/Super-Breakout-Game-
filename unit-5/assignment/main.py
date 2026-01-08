"""
Authors: Richard Liu and Anson Xiao
Date: December 15, 2025 
Description: This module contains the mainline logic to
run the Breakout game. The module imports from the sprites.py file
for pygame sprites used in the game. 
"""

import pygame
import sprites
import physics

class Main:
    """ This class defines the mainline logic of the Breakout game."""
    
    def __init__(self):
        # I - Initialize: Set up pygame, display, music, and game variables
        pygame.init()

        self.screen = pygame.display.set_mode((580, 700))
        pygame.display.set_caption("Super Breakout Game!")
        pygame.mixer.music.load("sound/mainmusic.mp3")
        pygame.mixer.music.set_volume(0.2)
        pygame.mixer.music.play(-1)

        # Default paddle width 
        self.paddle_width = 100  

        # Track brick count 
        self.total_bricks = 0  

        # Track if the paddle has shrunk 
        self.paddle_shrunk = False  
        self.initialize_entities()

        pygame.mouse.set_visible(False)
        self.loop()

        pygame.mouse.set_visible(True)

    def initialize_entities(self):
        """ 
        This method initializes background entities. There are no parameters
        and returns nothing.
        """
        # Create background surface
        self.background = pygame.Surface(self.screen.get_size())
        self.background = self.background.convert()
        
        # Create gradient background
        for y in range(self.screen.get_height()):
            color_ratio = y / self.screen.get_height()
            r = int(25 + (75 - 25) * color_ratio)
            g = int(25 + (0 - 25) * color_ratio)
            b = int(50 + (130 - 50) * color_ratio)
            pygame.draw.line(self.background, 
                             (r, g, b), 
                             (0, y), 
                             (self.screen.get_width(), y)
                             )
        
        # Draw title bar
        for i in range(55):
            shade = int(20 + (35 - 20) * (i / 55))
            pygame.draw.line(self.background, 
                             (shade, shade, shade + 20), 
                             (0, i), 
                             (self.screen.get_width(), i)
                             )
        
        # Add borders
        pygame.draw.rect(self.background, 
                         (255, 215, 0), 
                         (0, 0, self.screen.get_width(), 3)
                         )
        
        pygame.draw.rect(self.background, 
                         (255, 215, 0), 
                         (0, 53, self.screen.get_width(), 3)
                         )
        
        pygame.draw.line(self.background, 
                         (200, 170, 0), (0, 1), 
                         (self.screen.get_width(), 1)
                         )
        
        pygame.draw.line(self.background, 
                         (200, 170, 0), 
                         (0, 54), 
                         (self.screen.get_width(), 54)
                         )
        
        # Draw background to screen
        self.screen.blit(self.background, (0, 0)) 

    def init_player(self):
        """ 
        This method initializes sprite objects in the game. There are no parameters
        and returns nothing.
        """
        # I - Initialize: Create sprite objects for the game
        # Create score keeper
        self.score_keeper = sprites.ScoreKeeper(self.screen)

        # Create brick group
        self.bricks = pygame.sprite.Group()
        
        # Calculate brick grid starting position
        brick_x_start = (self.screen.get_width() - (18 * 24)) // 2
        brick_y_start = 60

        """
        Dict Categories: colour, shape, point value 

        Order:
        1. Purple stars
        2. Red hexagons
        3. Yellow pentagons
        4. Orange squares
        5. Green triangles
        6. Blue circles
        """
        brick_rows = [
            {"colour": (128, 0, 128), "shape": "star", "points": 6},        
            {"colour": (255, 0, 0), "shape": "hexagon", "points": 5},       
            {"colour": (255, 255, 0), "shape": "pentagon", "points": 4},    
            {"colour": (255, 165, 0), "shape": "square", "points": 3},       
            {"colour": (0, 255, 0), "shape": "triangle", "points": 2},     
            {"colour": (0, 100, 255), "shape": "circle", "points": 1}    
        ]
        
        # Create bricks in rows
        for row in range(len(brick_rows)):
            bricks = []
            row_data = brick_rows[row]
            for col in range(18):
                # Calculate brick position
                x = brick_x_start + (col * 24)
                y = brick_y_start + ((row + 1) * 25)
                brick = sprites.Brick(x, y, 
                                      row_data["colour"], 
                                      row_data["shape"], 
                                      row_data["points"]
                                      )
                bricks.append(brick)

            self.bricks.add(bricks)

        # Store initial brick count 
        self.total_bricks = len(self.bricks)  

        # Initialize sprite objects
        self.ball = sprites.Ball(self.screen)
        self.paddle = sprites.Paddle(self.screen, self.paddle_width)

        # Group sprite objects 
        self.allSprites = pygame.sprite.Group(
                                             self.ball, 
                                              self.paddle, 
                                              self.score_keeper,
                                              self.bricks
                                              )
        
        # Initialize physics engine
        self.physics_engine = physics.PhysicsEngine(self.screen, 
                                                     self.ball, 
                                                     self.paddle, 
                                                     self.bricks, 
                                                     self.score_keeper)

    def update_score(self):
        """ 
        This method updates the user's score upon hitting a brick. There are no parameters
        and returns a boolean True if game continues and False if player loses all lives.
        """
        # Use physics engine for collision detection
        if not self.physics_engine.update_all_collisions():
            return False
        
        # Check if half the bricks are destroyed and shrink paddle
        if not self.paddle_shrunk and len(self.bricks) <= self.total_bricks / 2:
            new_width = int(self.paddle_width * 0.5)
            self.paddle.resize_paddle(new_width)
            self.paddle_shrunk = True
        
        return True

    def refresh(self):
        """ 
        This method refreshes the sprites on the screen. There are no parameters
        and returns nothing.
        """
        # D - Draw: Clear, update, and draw all sprites to the screen
        self.allSprites.clear(self.screen, self.background)
        self.allSprites.update()
        self.allSprites.draw(self.screen)
        pygame.display.flip()

    def handle_controls(self, event, keep_going):
        """ 
        This method handles the user's controls of the game. It takes a pygame event
        object containing user input and a boolean indicating if game should continue,
        and returns an updated keep_going status as a boolean.
        """
        # E - Event: Handle user input events (quit, keyboard)
        # Handle quit event
        if event.type == pygame.QUIT:
            keep_going = False
        elif event.type == pygame.KEYDOWN:
            # Launch ball with up arrow
            if event.key == pygame.K_UP:
                self.ball.start_moving()

        return keep_going
    
    def handle_movement(self):
        """ 
        This method handles the movement of the paddle. There are no parameters
        and returns nothing.
        """
        # Use physics engine for paddle movement
        self.physics_engine.handle_paddle_movement()
    
    def update_game(self, keep_going):
        """ 
        This method updates the game state each frame. It takes a boolean indicating
        if game should continue and returns a tuple with the keep_going status and
        game_over status as a string or None.
        """
        # Update score and check for game over
        if not self.update_score():
            return False, 'loss'

        # Check for win condition
        if len(self.bricks) == 0 or self.score_keeper.winner():
            return False, 'win'

        # Refresh screen
        self.refresh()

        return keep_going, None  
    
    def render_intro_text(self, fonts):
        """
        This is a helper method to render introduction and objective text. The method
        takes a dictionary of fonts and returns a dictionary with rendered text surfaces
        and their positions.
        """
        title_font = fonts['title']
        medium_font = fonts['medium']
        small_font = fonts['small']
        
        # Create text surfaces
        intro_text = title_font.render("Welcome to Superbreakout!", 1, (255, 215, 0))
        objective_title = medium_font.render("HOW TO PLAY:", 1, (100, 255, 255))

        objective_text = small_font.render("Break all bricks by bouncing the ball with your paddle.", 
                                           1, 
                                           (200, 200, 200)
                                           )
        
        goal_text = small_font.render("Clear all bricks to win! You have 3 lives.", 
                                      1, 
                                      (200, 200, 200)
                                      )
        
        # Position text
        y_pos = 80
        intro_rect = intro_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        
        y_pos += 50
        objective_title_rect = objective_title.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 25
        objective_rect = objective_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 20
        goal_rect = goal_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        
        return {
            'texts': [intro_text, objective_title, objective_text, goal_text],
            'rects': [intro_rect, objective_title_rect, objective_rect, goal_rect],
            'next_y': y_pos
        }
    
    def render_controls_text(self, fonts, start_y):
        """
        This is a helper method to render controls text. The method takes a dictionary of 
        fonts and starting y position, returns a dictionary with rendered text surfaces and their positions.
        """
        medium_font = fonts['medium']
        small_font = fonts['small']
        
        # Create text surfaces
        controls_title = medium_font.render("CONTROLS:", 1, (100, 255, 255))
        controls_text = small_font.render("Move Paddle: A/D or Left/Right Arrow Keys", 1, (200, 200, 200))
        up_text = small_font.render("Launch Ball: UP Arrow Key", 1, (200, 200, 200))
        
        # Position text
        y_pos = start_y + 35
        controls_title_rect = controls_title.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 25
        controls_rect = controls_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 20
        up_rect = up_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        
        return {
            'texts': [controls_title, controls_text, up_text],
            'rects': [controls_title_rect, controls_rect, up_rect],
            'next_y': y_pos
        }
    
    def render_scoring_text(self, fonts, start_y):
        """
        This is a helper method to render scoring system text. The method takes a 
        dictionary of fonts and starting y position, returns a dictionary with 
        rendered text surfaces and their positions.
        """
        medium_font = fonts['medium']
        tiny_font = fonts['tiny']
        
        # Create text surfaces
        scoring_title = medium_font.render("SCORING SYSTEM:", 1, (100, 255, 255))
        score1 = tiny_font.render("Blue Stars: 1 point", 1, (100, 150, 255))
        score2 = tiny_font.render("Green Hexagons: 2 points", 1, (100, 255, 150))
        score3 = tiny_font.render("Orange Pentagons: 3 points", 1, (255, 180, 100))
        score4 = tiny_font.render("Yellow Squares: 4 points", 1, (255, 255, 100))
        score5 = tiny_font.render("Red Triangles: 5 points", 1, (255, 100, 100))
        score6 = tiny_font.render("Purple Circles: 6 points", 1, (200, 100, 255))
        
        # Position text
        y_pos = start_y + 35
        scoring_title_rect = scoring_title.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 22
        score1_rect = score1.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 18
        score2_rect = score2.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 18
        score3_rect = score3.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 18
        score4_rect = score4.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 18
        score5_rect = score5.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 18
        score6_rect = score6.get_rect(center=(self.screen.get_width() / 2, y_pos))
        
        return {
            'texts': [scoring_title, score1, score2, score3, score4, score5, score6],
            'rects': [scoring_title_rect, score1_rect, score2_rect, score3_rect, 
                     score4_rect, score5_rect, score6_rect],
            'next_y': y_pos
        }
    
    def render_paddle_selection(self, fonts, start_y, paddle_names):
        """
        This is a helper method to render paddle selection text. The method
        takes a dictionary of fonts, starting y position, and paddle names dictionary, 
        returns a dictionary with rendered text surfaces and their positions.
        """
        medium_font = fonts['medium']
        small_font = fonts['small']
        feedback_font = fonts['feedback']
        
        # Create text surfaces
        select_text = medium_font.render("SELECT PADDLE SIZE:", 1, 
                                         (100, 255, 255)
                                         )

        option1_text = small_font.render("1: Small   2: Medium   3: Large   4: Extra Large", 
                                         1, 
                                         (180, 180, 180)
                                         )
        
        current_name = paddle_names[self.paddle_width]
        feedback_text = feedback_font.render("Selected: " + current_name, 
                                             1, 
                                             (100, 255, 100)
                                             )
        
        start_text = medium_font.render("Press SPACE to Start!", 
                                        1, 
                                        (255, 255, 255)
                                        )
        
        # Position text
        y_pos = start_y + 35
        select_rect = select_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 25
        option1_rect = option1_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        y_pos += 25
        feedback_rect = feedback_text.get_rect(center=(self.screen.get_width() / 2, y_pos))
        start_rect = start_text.get_rect(center=(self.screen.get_width() / 2, 650))
        
        return {
            'texts': [select_text, option1_text, feedback_text, start_text],
            'rects': [select_rect, option1_rect, feedback_rect, start_rect]
        }
    
    def draw_paddle_preview(self):
        """
        Helper method to draw the paddle preview. There are no parameters and returns nothing.
        """
        paddle_preview_x = (self.screen.get_width() - self.paddle_width) // 2
        pygame.draw.rect(self.screen, 
                         (50, 100, 200), 
                         (paddle_preview_x, 590, self.paddle_width, 15)
                         )
        
        pygame.draw.rect(self.screen, 
                         (255, 255, 255), 
                         (paddle_preview_x, 590, self.paddle_width, 15), 
                         2
                         )
    
    def game_start_screen(self):
        """ 
        This method displays the introduction screen. There are no parameters
        and returns a boolean True if the user wants to start a game and False else.
        """
        # Create a clean background without title bar for tutorial
        tutorial_bg = pygame.Surface(self.screen.get_size())
        tutorial_bg = tutorial_bg.convert()
        
        # Create background from dark blue to purple
        for y in range(self.screen.get_height()):
            color_ratio = y / self.screen.get_height()
            r = int(25 + (75 - 25) * color_ratio)
            g = int(25 + (0 - 25) * color_ratio)
            b = int(50 + (130 - 50) * color_ratio)
            pygame.draw.line(tutorial_bg, (r, g, b), (0, y), (self.screen.get_width(), y))
        
        # Set up fonts
        fonts = {
            'title': pygame.font.SysFont("Georgia", 36, bold=True),
            'small': pygame.font.SysFont("Verdana", 14),
            'medium': pygame.font.SysFont("Verdana", 16, bold=True),
            'feedback': pygame.font.SysFont("Verdana", 18, bold=True),
            'tiny': pygame.font.SysFont("Verdana", 12)
        }
        
        # Paddle size names for feedback
        paddle_names = {50: "Small", 100: "Medium", 150: "Large", 260: "Extra Large"}

        waiting = True
        while waiting:
            self.screen.blit(tutorial_bg, (0, 0))
            
            # Render all text sections using helper methods
            intro_data = self.render_intro_text(fonts)

            controls_data = self.render_controls_text(fonts, 
                                                      intro_data['next_y']
                                                      )
            
            scoring_data = self.render_scoring_text(fonts, 
                                                    controls_data['next_y']
                                                    )
            
            paddle_data = self.render_paddle_selection(fonts, 
                                                       scoring_data['next_y'], 
                                                       paddle_names
                                                       )
            
            # Draw background box
            pygame.draw.rect(self.screen, (0, 0, 0), (20, 50, 540, 580))
            pygame.draw.rect(self.screen, (255, 215, 0), (20, 50, 540, 580), 3)

            # Blit all text sections
            for text, rect in zip(intro_data['texts'], intro_data['rects']):
                self.screen.blit(text, rect)
            
            for text, rect in zip(controls_data['texts'], controls_data['rects']):
                self.screen.blit(text, rect)
            
            for text, rect in zip(scoring_data['texts'], scoring_data['rects']):
                self.screen.blit(text, rect)
            
            for text, rect in zip(paddle_data['texts'], paddle_data['rects']):
                self.screen.blit(text, rect)
            
            # Draw paddle preview
            self.draw_paddle_preview()
            
            pygame.display.flip()

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                elif event.type == pygame.KEYDOWN:
                    # Determine the paddle width 
                    if event.key == pygame.K_1:
                        self.paddle_width = 50
                    elif event.key == pygame.K_2:
                        self.paddle_width = 100
                    elif event.key == pygame.K_3:
                        self.paddle_width = 150
                    elif event.key == pygame.K_4:
                        self.paddle_width = 260  
                    # Start the game 
                    elif event.key == pygame.K_SPACE:
                        return True 
                    
        return False
    
    def winner_screen(self, score):
        """ 
        This method displays a winner screen with options to restart, main menu, or quit.
        It takes an integer representing the player's final score and returns a string
        with user choice of 'restart', 'menu', or 'quit'.
        """
        # Set up fonts
        font = pygame.font.SysFont("Georgia", 48, bold=True)
        small_font = pygame.font.SysFont("Verdana", 18)

        # Create text surfaces
        winner_text = font.render("YOU WON!", 1, (255, 215, 0))  
        score_text = small_font.render("Final Score: %d / 378" % score, 
                                       1, 
                                       (255, 255, 255)
                                       )
        
        restart_text = small_font.render("R - Restart Game", 1, (200, 200, 200))
        menu_text = small_font.render("M - Main Menu", 1, (200, 200, 200))
        quit_text = small_font.render("Q - Quit", 1, (200, 200, 200))
        
        # Position text
        winner_rect = winner_text.get_rect(center=(self.screen.get_width()/2, 260))
        score_rect = score_text.get_rect(center=(self.screen.get_width()/2, 310))
        restart_rect = restart_text.get_rect(center=(self.screen.get_width()/2, 350))
        menu_rect = menu_text.get_rect(center=(self.screen.get_width()/2, 380))
        quit_rect = quit_text.get_rect(center=(self.screen.get_width()/2, 410))
        
        # Draw background box
        pygame.draw.rect(self.screen, 
                         (0, 0, 0), 
                         (self.screen.get_width()/2-180, 230, 360, 210)
                         )
        
        pygame.draw.rect(self.screen, 
                         (255, 215, 0), 
                         (self.screen.get_width()/2-180, 230, 360, 210), 
                         3
                         )
        
        # Display all text
        self.screen.blit(winner_text, winner_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)
        self.screen.blit(menu_text, menu_rect)
        self.screen.blit(quit_text, quit_rect)
        pygame.display.flip()
        
        # Wait for user input
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        return 'restart'
                    elif event.key == pygame.K_m:
                        return 'menu'
                    elif event.key == pygame.K_q:
                        return 'quit'
        return 'quit'
    
    def game_over_screen(self, score):
        """ 
        This method displays a game over screen. It takes an integer representing
        the player's final score and returns a string with user choice of 'restart',
        'menu', or 'quit'.
        """
        # Set up fonts
        font = pygame.font.SysFont("Georgia", 48, bold=True)
        small_font = pygame.font.SysFont("Verdana", 18)

        # Create text surfaces
        score_text = font.render("You got %d!" % score, 1, (255, 100, 100))
        restart_text = small_font.render("R - Restart Game", 1, (200, 200, 200))
        menu_text = small_font.render("M - Main Menu", 1, (200, 200, 200))
        quit_text = small_font.render("Q - Quit", 1, (200, 200, 200))
        
        # Position text
        score_rect = score_text.get_rect(center=(self.screen.get_width()/2, 260))
        restart_rect = restart_text.get_rect(center=(self.screen.get_width()/2, 310))
        menu_rect = menu_text.get_rect(center=(self.screen.get_width()/2, 340))
        quit_rect = quit_text.get_rect(center=(self.screen.get_width()/2, 370))
        
        # Draw background box - made wider and taller
        pygame.draw.rect(self.screen, 
                         (0, 0, 0), 
                         (self.screen.get_width()/2-200, 230, 400, 170)
                         )
        
        pygame.draw.rect(self.screen, 
                         (255, 255, 255), 
                         (self.screen.get_width()/2-200, 230, 400, 170), 
                         3
                         )
        
        # Display text
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)
        self.screen.blit(menu_text, menu_rect)
        self.screen.blit(quit_text, quit_rect)
        pygame.display.flip()
        
        # Wait for user input
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        return 'restart'
                    elif event.key == pygame.K_m:
                        return 'menu'
                    elif event.key == pygame.K_q:
                        return 'quit'
        return 'quit'
    
    def loop(self):
        """ 
        Main game loop. There are no parameters and returns nothing.
        """
        # Set up game clock
        clock = pygame.time.Clock()
        keep_going = True

        # Show start screen and get paddle selection
        keep_going = self.game_start_screen()
        if not keep_going:
            return
        
        # Redraw the background with title bar after tutorial
        self.initialize_entities()
        
        # Initialize player after paddle width is selected
        self.init_player()

        # Main game loop
        while keep_going:
            # T - Timing: Control frame rate
            clock.tick(60)

            # E - Event: Handle user input
            for event in pygame.event.get():
                keep_going = self.handle_controls(event, keep_going)
            
            # E - Event: Handle paddle movement
            self.handle_movement()

            # A - Alter: Update game state
            keep_going, game_over = self.update_game(keep_going)
            
            # Handle game over conditions
            if game_over:
                score = self.score_keeper.get_score()
                self.refresh()
                
                if game_over == 'win':
                    # Player won - show winner screen
                    self.score_keeper.winning_sound()
                    choice = self.winner_screen(score)
                    if choice == 'restart':
                        # Reset game with same paddle width
                        self.paddle_shrunk = False
                        self.initialize_entities()
                        self.init_player()
                        keep_going = True
                    elif choice == 'menu':
                        # Go back to main menu
                        self.paddle_width = 100
                        self.paddle_shrunk = False
                        keep_going = self.game_start_screen()
                        if keep_going:
                            self.initialize_entities()
                            self.init_player()
                    else:
                        keep_going = False
                else:
                    # Player lost - show game over screen
                    self.score_keeper.losing_sound()
                    choice = self.game_over_screen(score)
                    if choice == 'restart':
                        # Reset game
                        self.paddle_width = 100  
                        self.paddle_shrunk = False
                        self.initialize_entities()
                        self.init_player()
                        keep_going = True
                    elif choice == 'menu':
                        # Go back to main menu
                        self.paddle_width = 100
                        self.paddle_shrunk = False
                        keep_going = self.game_start_screen()
                        if keep_going:
                            self.initialize_entities()
                            self.init_player()
                    else:
                        keep_going = False

        # Quit pygame
        pygame.quit()

Main()