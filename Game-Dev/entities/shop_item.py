from pygame import Vector2
import math
import random
import pygame
from utils.utils import load_sprite
import os

class ShopItem:
    def __init__(self, name, price, pos, is_weapon=True):
        self.name = name
        self.price = price
        self.pos = Vector2(pos)
        self.radius = 24
        self.is_weapon = is_weapon
        self.is_locked = False
        self.hover = False
        self.float_offset = 0
        self.float_time = random.random() * math.pi * 2  # Random starting phase
        # Try loading an icon for the item from assets/ (fallback drawn if missing)
        self.sprite = None
        try:
            # Let utils.load_sprite resolve the correct asset path relative to
            # the project (it knows ASSETS_DIR), instead of relying on
            # os.path.exists with the process CWD. Use the item name directly
            # — load_sprite will try normalized names (e.g., 'shotgun' vs
            # 'Shotgun'). Then scale to the 48x48 shop icon size.
            self.sprite = load_sprite(name, (180,160,60), is_weapon=False)
            if self.sprite:
                self.sprite = pygame.transform.scale(self.sprite, (48, 48))
        except Exception:
            # If loading fails, leave sprite as None and let draw() handle fallback
            self.sprite = None

    def draw(self, surf, player_coins):
        FONT = pygame.font.SysFont("Consolas", 16)
        
        # Update floating animation
        self.float_time += 0.05
        self.float_offset = math.sin(self.float_time) * 4
        
        # Draw glowing circle beneath
        alpha_surf = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        for r in range(3):
            alpha = 100 - r * 30
            pygame.draw.circle(alpha_surf, (100, 180, 255, alpha), 
                             (self.radius * 2, self.radius * 2), 
                             self.radius + r * 2)
        surf.blit(alpha_surf, 
                 (self.pos.x - self.radius * 2, 
                  self.pos.y - self.radius * 2 + self.float_offset))

        # Draw item background (or sprite)
        draw_x = int(self.pos.x)
        draw_y = int(self.pos.y + self.float_offset)
        if self.sprite:
            rect = self.sprite.get_rect(center=(draw_x, draw_y))
            surf.blit(self.sprite, rect)
        else:
            pygame.draw.circle(surf, (40, 45, 60), (draw_x, draw_y), self.radius)
            pygame.draw.circle(surf, (80, 90, 120), (draw_x, draw_y), self.radius, 2)

        # Draw lock status if locked
        if self.is_locked:
            lock_pos = Vector2(self.pos.x + self.radius * 0.7, 
                             self.pos.y - self.radius * 0.7 + self.float_offset)
            pygame.draw.circle(surf, (255, 215, 0), lock_pos, 8)
            pygame.draw.circle(surf, (40, 40, 40), lock_pos, 8, 2)
            pygame.draw.circle(surf, (180, 150, 0), lock_pos, 4)

        # Draw item name and price when hovering
        if self.hover:
            # Name
            name_text = FONT.render(self.name, True, (255, 255, 255))
            name_rect = name_text.get_rect(centerx=self.pos.x, 
                                         bottom=self.pos.y - self.radius - 5)
            surf.blit(name_text, name_rect)
            
            # Price
            color = (255, 255, 255) if player_coins >= self.price else (255, 100, 100)
            price_text = FONT.render(f"{self.price}", True, color)
            price_rect = price_text.get_rect(centerx=self.pos.x, 
                                           top=self.pos.y + self.radius + 5)
            # Draw coin icon
            pygame.draw.circle(surf, (255, 215, 0), 
                             (price_rect.left - 10, price_rect.centery), 6)
            surf.blit(price_text, price_rect)