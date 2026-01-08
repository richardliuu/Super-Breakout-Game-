"""
Authors: Richard Liu and Anson Xiao
Date: December 18, 2025 
Description: This module contains the physics and collision detection logic
for the Breakout game. It handles ball-brick collisions, ball-paddle collisions,
boundary checking, and movement calculations.
"""

import pygame


class PhysicsEngine:
    """
    This class handles all physics calculations and collision detection
    for the Breakout game.
    """
    
    def __init__(self, screen, ball, paddle, bricks, score_keeper):
        """
        This method accepts screen (Surface), ball (Ball sprite), paddle (Paddle sprite),
        bricks (Group), and score_keeper (ScoreKeeper sprite). Initializes the physics
        engine with game objects. It does not return anything.
        """
        self.screen = screen
        self.ball = ball
        self.paddle = paddle
        self.bricks = bricks
        self.score_keeper = score_keeper
        
    def check_brick_collision(self):
        """
        This method does not accept any parameters. Checks for ball-brick collisions
        and handles collision response. It returns True if a collision occurred, False otherwise.
        """
        # Check for brick collisions 
        hit_bricks = pygame.sprite.spritecollide(self.ball, self.bricks, False)
        
        if hit_bricks:
            # Only process the first brick hit
            brick = hit_bricks[0]
            points = brick.get_points()
            self.score_keeper.player_scored(points)
            
            # Move ball back to prevent multiple collisions
            self.ball.rect.centery -= self.ball._Ball__dy
            
            # Determine collision direction
            ball_center_x = self.ball.rect.centerx
            ball_center_y = self.ball.rect.centery
            brick_center_x = brick.rect.centerx
            brick_center_y = brick.rect.centery
            
            # Calculate the overlap on each axis
            delta_x = ball_center_x - brick_center_x
            delta_y = ball_center_y - brick_center_y
            
            # Determine if collision is more horizontal or vertical
            if abs(delta_x) > abs(delta_y):
                # Side collision
                self.ball.change_horizontal_direction()
            else:
                # Top or bottom collision
                self.ball.change_direction()
            
            # Play break sound and remove the brick
            brick.break_sound()
            brick.kill()
            
            # Move all remaining bricks down
            for remaining_brick in self.bricks:
                remaining_brick.move_down(3)
            
            return True
        
        return False
    
    def check_paddle_collision(self):
        """
        This method does not accept any parameters. Checks for ball-paddle collision
        and handles bounce response. It returns True if a collision occurred, False otherwise.
        """
        if self.ball.rect.colliderect(self.paddle.rect):
            self.ball.change_direction()
            return True
        return False
    
    def check_ball_out_of_bounds(self):
        """
        This method does not accept any parameters. Checks if the ball fell off the
        bottom of the screen and handles life loss. It returns True if ball is in play,
        False if all lives are lost.
        """
        if self.ball.rect.bottom > self.screen.get_height():
            self.score_keeper.lose_life()
            self.score_keeper.life_sound()
            self.ball.reset_direction()
            
            # Reset ball position if lives remaining
            if self.score_keeper.get_lives() > 0:
                self.ball.rect.center = (self.screen.get_width()/2, 
                                        self.screen.get_height()/1.25)
                self.ball.moving = False
                return True
            else:
                return False
        
        return True
    
    def handle_paddle_movement(self):
        """
        This method does not accept any parameters. Handles keyboard input
        for paddle movement (arrow keys and WASD). It does not return anything.
        """
        # Check which keys are pressed
        keys = pygame.key.get_pressed()
        
        # Move paddle left
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.paddle.change_direction(-1)
        # Move paddle right
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.paddle.change_direction(1)
        # Stop paddle
        else:
            self.paddle.change_direction(0)
    
    def update_all_collisions(self):
        """
        This method does not accept any parameters. Updates all collision checks
        and returns False if the game should end (all lives lost), True otherwise.
        """
        # Check brick collisions
        self.check_brick_collision()
        
        # Check paddle collisions
        self.check_paddle_collision()
        
        # Check if ball fell off screen
        if not self.check_ball_out_of_bounds():
            return False
        
        return True
