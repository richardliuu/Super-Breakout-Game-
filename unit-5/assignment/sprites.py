"""
Authors: Richard Liu and Anson Xiao
Date: December 15, 2025 
Description: This module contains the code for 
the sprites used in the Breakout Game. The module contains
sprites for the ball, paddle, scorekeeper, and brick sprites.
"""

# Import modules 
import pygame
import random

class Ball(pygame.sprite.Sprite): 
    """
    This class creates the sprite object for the ball in the Breakout game.
    """
    
    def __init__(self, screen): 
        """
        This class accepts a screen object. This is a class for the ball 
        in the Breakout game. It does not return anything.
        """
        pygame.sprite.Sprite.__init__(self) 
        
        # Create ball surface and draw white circle
        self.image = pygame.Surface((20, 20)) 
        self.image.fill((0, 0, 0)) 
        self.image.set_colorkey((0, 0, 0))
        pygame.draw.circle(self.image, (255, 255, 255), (10, 10), 10, 0)
        
        # Set initial position
        self.rect = self.image.get_rect() 
        self.rect.center = (screen.get_width()/2, screen.get_height()/1.25)
        
        # Initialize movement variables
        self.__screen = screen 
        self.__dx = random.choice([4, -4, -5, 5, -6, 6, -3, 3])
        self.__dy = -6
        self.moving = False

    def start_moving(self):
        """
        This method does not accept any parameters. This method defines 
        the moving state for the ball. It does not return anything.
        """
        self.moving = True

    def reset_direction(self):
        """
        This method does not accept any parameters. This method resets 
        the ball's direction to move upward. It does not return anything.
        """
        self.__dy = -6

    def change_direction(self): 
        """
        This method does not accept any parameters. This method 
        changes the ball's y_direction upon contact with an object. 
        It does not return anything.
        """
        self.__dy = -self.__dy

    def change_horizontal_direction(self):
        """
        This method does not accept any parameters. This method changes the ball's 
        x_direction upon side collision. It does not return anything.
        """
        self.__dx = -self.__dx

    def update(self): 
        """
        This method does not accept any parameters. This method updates the ball's 
        position and handles wall collisions. It does not return anything.
        """
        # Don't move if ball hasn't started
        if not self.moving:
            return
        
        # Handle horizontal movement and wall collisions
        if ((self.rect.left > 0) and (self.__dx < 0)) or \
        ((self.rect.right < self.__screen.get_width()) and (self.__dx > 0)):  
            self.rect.left += self.__dx 
        else: 
            self.__dx = -self.__dx
        
        # Handle vertical movement and wall collisions
        if ((self.rect.top > 40) and (self.__dy < 0)) or \
        ((self.rect.bottom < self.__screen.get_height()) and (self.__dy > 0)): 
            self.rect.top += self.__dy
        else: 
            self.__dy = -self.__dy


class Paddle(pygame.sprite.Sprite): 
    """ This class is for the player paddle. """
    def __init__(self, screen, width=100): 
        pygame.sprite.Sprite.__init__(self) 
        
        self.__width = width
        self.image = pygame.Surface((width, 20)) 
        self.image = self.image.convert() 
        
        # Fill paddle with nice blue color
        self.image.fill((50, 100, 200))
        
        # Add stripe in the middle
        pygame.draw.line(self.image, (150, 200, 255), (5, 8), (width - 5, 8), 2)
        
        # Add white border
        pygame.draw.rect(self.image, (255, 255, 255), (0, 0, width, 20), 2)
        
        self.rect = self.image.get_rect() 
        self.rect.bottom = screen.get_height() - 20
        self.rect.centerx = screen.get_width()/2 
        self.__screen = screen
        self.__dx = 0

    def resize_paddle(self, width):
        """
        This method accepts width (int) for the new paddle size. 
        This method resizes the paddle to a new width. It does not return anything.
        """
        # Save current center position
        old_centerx = self.rect.centerx
        
        # Create new paddle surface with new width
        self.__width = width
        self.image = pygame.Surface((width, 20)) 
        self.image = self.image.convert() 
        
        # Fill paddle with nice blue color
        self.image.fill((50, 100, 200))
        
        # Add stripe in the middle to the paddle 
        pygame.draw.line(self.image, (150, 200, 255), (5, 8), (width-5, 8), 2)
        
        # Add white border
        pygame.draw.rect(self.image, (255, 255, 255), (0, 0, width, 20), 2)
        
        # Reposition paddle at same center
        self.rect = self.image.get_rect()
        self.rect.bottom = self.__screen.get_height() - 20
        self.rect.centerx = old_centerx

    def change_direction(self, direction): 
        """
        This method accepts direction (int) for horizontal movement. 
        This method updates the direction of the paddle horizontally. 
        It does not return anything.
        """
        self.__dx = direction

    def update(self): 
        """
        This method does not accept any parameters. 
        This method updates the position of the paddle. 
        It does not return anything.
        """
        # Move paddle if direction is set
        if self.__dx != 0:
            move_amount = self.__dx * 6
            new_position = self.rect.left + move_amount
            
            # Only move if paddle stays within screen bounds
            if new_position >= 0 and new_position + self.rect.width <= self.__screen.get_width():
                self.rect.left = new_position


class ScoreKeeper(pygame.sprite.Sprite): 
    """ This class is a pygame sprite for the score keeping object in the game. """
    def __init__(self, screen): 
        pygame.sprite.Sprite.__init__(self)  
        
        # Set up font for score display
        self.__font = pygame.font.SysFont("Arial", 36) 
        
        # Initialize game stats
        self.__player_score = 0 
        self.__life = 3
        self.__last_message = None
        
        # Store screen reference
        self.__screen = screen
        self.image = None
        self.rect = None
        
        # Load heart images
        self.__red_heart = pygame.image.load("unit-5/assignment/imgs/red_heart.png")
        self.__black_heart = pygame.image.load("unit-5/assignment/imgs/black_heart.png")
        
        # Scale hearts to appropriate size (e.g., 30x30 pixels)
        self.__red_heart = pygame.transform.scale(self.__red_heart, (30, 30))
        self.__black_heart = pygame.transform.scale(self.__black_heart, (30, 30))

    def player_scored(self, points): 
        """
        This method accepts points (int) to add to the player's score. 
        This method updates the amount of points the user has. 
        It does not return anything.
        """
        self.__player_score += points

    def lose_life(self):
        """
        This method does not accept any parameters.
        This method lowers the amount of lives a user has. 
        It does not return anything.
        """
        self.__life -= 1

    def get_lives(self):
        """
        This method does not accept any parameters. 
        This method returns the user's remaining lives. 
        It returns the number of lives (int).
        """
        return self.__life

    def get_score(self):
        """
        This method does not accept any parameters. 
        This method returns the user's current score. 
        It returns the player's score (int).
        """
        return self.__player_score

    def winner(self): 
        """
        This method does not accept any parameters. 
        This method checks whether the user has won the game. 
        It returns 1 (int) if won, None otherwise.
        """
        if self.__player_score == 378: 
            return 1

    def life_sound(self):
        """
        This method does not accept any parameters. 
        This method plays the sound effect when a life is lost. 
        It does not return anything.
        """
        pygame.mixer.music.load("unit-5/assignment/sound/loselife.wav")
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(1)

    def winning_sound(self):
        """
        This method does not accept any parameters. 
        This method plays the winning sound when the user wins. 
        It does not return anything.
        """
        pygame.mixer.music.load("unit-5/assignment/sound/winning_sound.mp3")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(1)

    def losing_sound(self):
        """
        This method does not accept any parameters. 
        This method plays the losing sound when all lives are lost. 
        It does not return anything.
        """
        pygame.mixer.music.load("unit-5/assignment/sound/losing_sound.mp3")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(1)

    def update(self): 
        # Format score message
        score_value = self.__player_score
        
        # Only re-render if the message has changed or lives changed
        current_state = (score_value, self.__life)
        if current_state != self.__last_message:
            self.__last_message = current_state
            
            # Render score text with label
            score_text = self.__font.render("Score: %d" % score_value, True, (255, 215, 0))
            
            # Render lives label
            lives_label = self.__font.render("Lives:", True, (255, 215, 0))
            
            # Calculate dimensions
            hearts_width = 3 * 35  
            
            # Create a full-width surface for both score and hearts
            screen_width = self.__screen.get_width()
            total_height = max(score_text.get_height(), 30)
            
            # Create transparent surface spanning the full width
            self.image = pygame.Surface((screen_width, total_height + 4), pygame.SRCALPHA)
            
            # Blit score text on the left side
            self.image.blit(score_text, (20, 4))
            
            # Blit lives label on the right side
            lives_label_x = screen_width - hearts_width - lives_label.get_width() - 30 
            self.image.blit(lives_label, (lives_label_x, 4))
            
            # Draw hearts on the right side 
            heart_x = screen_width - hearts_width - 20  
            for i in range(3):
                if i < self.__life:
                    # Red heart for remaining lives
                    self.image.blit(self.__red_heart, (heart_x, 2))
                else:
                    # Black heart for lost lives
                    self.image.blit(self.__black_heart, (heart_x, 2))
                heart_x += 35 
            
            # Position at top
            self.rect = self.image.get_rect() 
            self.rect.topleft = (0, 10)


class Brick(pygame.sprite.Sprite):
    """ This class defines the pygame sprite object for bricks in the Breakout game."""

    def __init__(self, x, y, colour, shape, points=1):
        """
        This method accepts x (int), y (int), colour (tuple), shape (str), 
        and optional points (int). This class defines the pygame sprite object 
        for bricks in the Breakout game. It does not return anything.
        """
        pygame.sprite.Sprite.__init__(self)
        
        # Store brick properties
        self.__colour = colour
        self.__shape = shape
        self.__points = points
        self.__angle = 0
        
        # Create base surface 
        self.base_image = pygame.Surface((22, 22))
        self.base_image.fill((0, 0, 0))
        self.base_image.set_colorkey((0, 0, 0))
        self.draw_base_shape()
        
        # Set initial image and position
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect()
        self.rect.left = x
        self.rect.top = y

    def draw_base_shape(self):
        """
        This method does not accept any parameters.
        This method draws the brick shape on the base surface. 
        It does not return anything.
        """
        if self.__shape == "circle":
            # Draw filled circle with white outline
            pygame.draw.circle(self.base_image, self.__colour, (11, 11), 10)
            pygame.draw.circle(self.base_image, (255, 255, 255), (11, 11), 10, 1)
        elif self.__shape == "triangle":
            # Draw triangle with white outline
            points = [(11, 2), (2, 20), (20, 20)]
            pygame.draw.polygon(self.base_image, self.__colour, points)
            pygame.draw.polygon(self.base_image, (255, 255, 255), points, 1)
        elif self.__shape == "square":
            # Draw square with white outline
            pygame.draw.rect(self.base_image, self.__colour, (2, 2, 18, 18))
            pygame.draw.rect(self.base_image, (255, 255, 255), (2, 2, 18, 18), 1)
        elif self.__shape == "pentagon":
            # Build pentagon points and draw with white outline
            points = []
            for i in range(5):
                if i == 0:
                    points.append((11, 1))
                elif i == 1:
                    points.append((20, 8))
                elif i == 2:
                    points.append((17, 19))
                elif i == 3:
                    points.append((5, 19))
                elif i == 4:
                    points.append((2, 8))
            pygame.draw.polygon(self.base_image, self.__colour, points)
            pygame.draw.polygon(self.base_image, (255, 255, 255), points, 1)
        elif self.__shape == "hexagon":
            # Draw hexagon with white outline
            points = [(19, 6), (19, 16), (11, 21), (3, 16), (3, 6), (11, 1)]
            pygame.draw.polygon(self.base_image, self.__colour, points)
            pygame.draw.polygon(self.base_image, (255, 255, 255), points, 1)
        elif self.__shape == "star":
            # Draw star with white outline
            points = [(11, 1), 
                      (13, 8), 
                      (21, 8), 
                      (15, 13), 
                      (17, 21), 
                      (11, 16), 
                      (5, 21), 
                      (7, 13), 
                      (1, 8), 
                      (9, 8)
                      ]
            
            pygame.draw.polygon(self.base_image, self.__colour, points)
            pygame.draw.polygon(self.base_image, (255, 255, 255), points, 1)

    def update(self):
        """
        This method does not accept any parameters. 
        This method updates the brick rotation animation. It does not return anything.
        """
        # Increment rotation angle
        self.__angle += 1
        
        # Rotate surface and maintain center position
        center = self.rect.center
        self.image = pygame.transform.rotate(self.base_image, self.__angle)
        self.rect = self.image.get_rect(center=center)

    def get_points(self):
        """
        This method does not accept any parameters. 
        This method returns the points that hitting a brick gives. 
        It returns the point value (int).
        """
        return self.__points

    def move_down(self, pixels):
        """
        This method accepts pixels (int) to move the brick down. 
        This method moves the brick down by specified pixels. 
        It does not return anything.
        """
        self.rect.top += pixels
    
    def break_sound(self):
        """
        This method does not accept any parameters. 
        This method plays the sound effect when a brick breaks. 
        It does not return anything.
        """
        break_sound = pygame.mixer.Sound("unit-5/assignment/sound/blockbreak.wav")
        break_sound.set_volume(0.3)
        break_sound.play()