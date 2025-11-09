from pygame import Vector2
import pygame
import random
import math

class ManaDrop:
    def __init__(self, x, y):
        self.pos = Vector2(x, y)
        self.radius = 10
        # Q1: random mana between 10 and 30
        self.mana_val = random.randint(10, 30)

    def update(self, dt, player):
        # pick up if close to player
        if (self.pos - player.pos).length() < player.radius + self.radius:
            player.mana = min(player.max_mana, player.mana + self.mana_val)
            return True
        return False

    def draw(self, surf):
        pygame.draw.circle(surf, (80, 200, 255), (int(self.pos.x), int(self.pos.y)), self.radius)
        pygame.draw.circle(surf, (200, 240, 255), (int(self.pos.x), int(self.pos.y)), self.radius, 2)

class ShopChest:
    def __init__(self, pos=None):
        from systems.weapon import WEAPONS, WEAPON_PRICES
        from systems.armor import ARMORS
        from entities.shop_item import ShopItem
        
        self.pos = Vector2(pos) if pos else Vector2(pygame.display.get_surface().get_width()/2, pygame.display.get_surface().get_height()/2)
        self.reroll_cost = 40
        self.reroll_pos = self.pos + Vector2(0, 80)  # Reroll button below items
        
        # Initialize shop items
        self.items = []
        self.refresh_items()
    
    def refresh_items(self, keep_locked=True):
        from systems.weapon import WEAPONS, WEAPON_PRICES
        from systems.armor import ARMORS
        from entities.shop_item import ShopItem
        
        # Keep locked items
        locked_items = [item for item in self.items if item.is_locked] if keep_locked else []
        locked_names = [item.name for item in locked_items]
        
        # Get available items pool
        weapon_pool = [(name, WEAPON_PRICES[name], True) for name in WEAPONS.keys()]
        armor_pool = [(name, ARMORS[name].price, False) for name in ARMORS.keys() if name != "None"]
        pool = weapon_pool + armor_pool
        
        # Remove locked items from pool
        pool = [item for item in pool if item[0] not in locked_names]
        
        # Choose new items
        new_items = []
        if pool:
            num_new = 5 - len(locked_items)
            selected = random.sample(pool, min(num_new, len(pool)))
            
            # Create shop items in a horizontal line
            item_spacing = 80
            total_width = (len(selected) - 1) * item_spacing
            start_x = self.pos.x - total_width / 2
            
            for i, (name, price, is_weapon) in enumerate(selected):
                pos = Vector2(start_x + i * item_spacing, self.pos.y)
                new_items.append(ShopItem(name, price, pos, is_weapon))
        
        # Combine locked and new items
        self.items = locked_items + new_items

    def draw(self, surf):
        FONT = pygame.font.SysFont("Consolas", 18)
        SMALLFONT = pygame.font.SysFont("Consolas", 14)
        
        # Draw instructions at the top
        instructions = [
            ("Left-click to buy", (255, 255, 255)),
            ("Right-click to lock", (255, 215, 0)),
            (f"R to reroll ({self.reroll_cost} coins)", (100, 180, 255))
        ]
        
        total_width = sum(FONT.size(text)[0] + 20 for text, _ in instructions)
        current_x = (surf.get_width() - total_width) / 2
        
        for text, color in instructions:
            text_surf = FONT.render(text, True, color)
            surf.blit(text_surf, (current_x, 20))
            current_x += text_surf.get_width() + 20
            
        # Draw reroll button below items
        pygame.draw.circle(surf, (80, 120, 255), (int(self.reroll_pos.x), int(self.reroll_pos.y)), 15)
        pygame.draw.circle(surf, (160, 200, 255), (int(self.reroll_pos.x), int(self.reroll_pos.y)), 15, 2)
        reroll_text = FONT.render("R", True, (255, 255, 255))
        surf.blit(reroll_text, (self.reroll_pos.x - reroll_text.get_width()/2, self.reroll_pos.y - reroll_text.get_height()/2))

class Portal:
    def __init__(self, pos=None):
        self.pos = Vector2(pos) if pos else Vector2(pygame.display.get_surface().get_width()/2 + 120, pygame.display.get_surface().get_height()/2)
        self.radius = 28
        self.timer = 0.0

    def update(self, dt):
        self.timer += dt

    def draw(self, surf):
        SMALLFONT = pygame.font.SysFont("Consolas", 14)
        # Blue glowing circle with pulsing alpha
        pulse = (math.sin(self.timer * 3.0) + 1) * 0.5  # 0..1
        alpha_outer = int(100 + pulse * 120)
        r = int(self.radius + pulse * 6)
        s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (60,140,255, alpha_outer), (r,r), r)
        pygame.draw.circle(s, (160,220,255, 200), (r,r), int(self.radius*0.6))
        surf.blit(s, (self.pos.x - r, self.pos.y - r - 8))
        # small emblem
        surf.blit(SMALLFONT.render("PORTAL", True, (20,20,60)), (self.pos.x-22, self.pos.y-8))