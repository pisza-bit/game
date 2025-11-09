import pygame
from pygame import Vector2
from systems.weapon import WEAPONS, WEAPON_PRICES
from systems.armor import ARMORS

def draw_shop_ui(surf, player, shop_chest):
    # Draw coins counter in top-right
    FONT = pygame.font.SysFont("Consolas", 18)
    coin_text = FONT.render(f"Coins: {player.coins}", True, (255,215,0))
    surf.blit(coin_text, (surf.get_width() - coin_text.get_width() - 20, 20))
    
    # Draw items and detect hover
    mouse_pos = Vector2(pygame.mouse.get_pos())
    for item in shop_chest.items:
        item.hover = (mouse_pos - item.pos).length() <= item.radius * 1.5
        item.draw(surf, player.coins)
    
    # Draw the shop chest itself last (on top)
    shop_chest.draw(surf)

def handle_shop_interaction(player, shop_chest, mouse_pos, mouse_buttons):
    mouse_vec = Vector2(mouse_pos)
    
    # Check reroll button
    if (mouse_vec - shop_chest.reroll_pos).length() <= 15:
        if mouse_buttons[0]:  # Left click
            if player.coins >= shop_chest.reroll_cost:
                player.coins -= shop_chest.reroll_cost
                shop_chest.refresh_items()
                shop_chest.reroll_cost = min(shop_chest.reroll_cost + 20, 100)  # Increase reroll cost
                return True
    
    # Check item interactions
    for item in shop_chest.items:
        if (mouse_vec - item.pos).length() <= item.radius:
            if mouse_buttons[0]:  # Left click to buy
                if item.is_weapon:
                    if player.coins >= item.price:
                        player.coins -= item.price
                        player.weapon = WEAPONS[item.name]
                        return True
                else:
                    armor = ARMORS.get(item.name)
                    if armor and player.coins >= item.price:
                        player.coins -= item.price
                        player.armor = armor
                        return True
            elif mouse_buttons[2]:  # Right click to toggle lock
                item.is_locked = not item.is_locked
                return True
    
    return False