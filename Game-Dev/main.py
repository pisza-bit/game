"""
Rosemary Island Demo - Soul Knight Style (modified)
Requirements: pygame (pip install pygame)
Features added:
 - Enemy mana drop orbs (25% chance, random 10-30 mana)
 - Ground shop chest that spawns at wave end with 5 random items
 - Blue glowing portal spawns with the shop; entering it advances to next wave
"""

import pygame
import sys
import random
from pygame import Vector2
import math

from entities.player import Player
from entities.enemy import Enemy
from entities.projectile import Projectile
from entities.pickups import ManaDrop, ShopChest, Portal
from systems.game_manager import GameManager
from systems.shop import draw_shop_ui, handle_shop_interaction
from ui.hud import draw_hud
from utils.utils import load_sprite

pygame.init()
WIDTH, HEIGHT = 1280, 960
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rosemary Island Demo - Soul Knight Style")
FONT = pygame.font.SysFont("Consolas", 18)
BIGFONT = pygame.font.SysFont("Consolas", 28)
SMALLFONT = pygame.font.SysFont("Consolas", 14)

CLOCK = pygame.time.Clock()
FPS = 60

# Game states
GAME_STATE = "CHARACTER_SELECT"  # CHARACTER_SELECT, PLAYING, SHOP, GAME_OVER



# Main game function
def main():
    global GAME_STATE
    # Character selection
    selected = None
    while GAME_STATE == "CHARACTER_SELECT":
        WIN.fill((12,12,16))
        WIN.blit(BIGFONT.render("Select Character: 1 Arsonist  2 Siren  3 Aegis-42", True, (255,255,255)), (80, 60))
        WIN.blit(FONT.render("Rosemary Island Mode - Survive waves and buy equipment!", True, (100,255,100)), (80, 120))
        
        # Load character preview sprites
        arsonist_sprite = load_sprite("arsonist.png", (200,50,30))
        siren_sprite = load_sprite("siren.png", (100,50,180))
        aegis_sprite = load_sprite("aegis42.png", (80,110,200))
        
        WIN.blit(arsonist_sprite, (120,220))
        WIN.blit(siren_sprite, (320,220))
        WIN.blit(aegis_sprite, (520,220))
        
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    selected = 'arsonist'; GAME_STATE = "PLAYING"
                elif event.key == pygame.K_2:
                    selected = 'siren'; GAME_STATE = "PLAYING"
                elif event.key == pygame.K_3:
                    selected = 'aegis'; GAME_STATE = "PLAYING"
        CLOCK.tick(FPS)
    
    # Initialize game
    player = Player(WIDTH//2, HEIGHT//2, selected)
    projectiles = []
    enemies = []
    particles = []
    mana_drops = []
    shop_chest = None
    portal = None
    game_manager = GameManager()
    
    running = True
    while running:
        dt = CLOCK.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if GAME_STATE == "PLAYING":
                    if event.key == pygame.K_e and player.hp > 0:
                        player.use_skill(projectiles, enemies, particles)
                    elif event.key == pygame.K_r:
                        if player.hp <= 0:
                            GAME_STATE = "CHARACTER_SELECT"
                        elif shop_chest and player.coins >= shop_chest.reroll_cost:
                            # Handle reroll
                            player.coins -= shop_chest.reroll_cost
                            shop_chest.refresh_items()
                            shop_chest.reroll_cost = min(shop_chest.reroll_cost + 20, 100)
            
            elif event.type == pygame.MOUSEBUTTONDOWN and GAME_STATE == "PLAYING":
                # Handle shop interactions while playing
                if shop_chest:
                    handle_shop_interaction(player, shop_chest, pygame.mouse.get_pos(), pygame.mouse.get_pressed())
        
        if GAME_STATE == "PLAYING":
            keys = pygame.key.get_pressed()
            
            # Update game
            if player.hp > 0:
                # Determine if mouse is hovering any shop item (disable shooting when hovering)
                can_shoot = True
                if shop_chest:
                    mx, my = pygame.mouse.get_pos()
                    mpos = Vector2(mx, my)
                    for item in shop_chest.items:
                        if (mpos - item.pos).length() <= item.radius * 1.5:
                            can_shoot = False
                            break

                player.update(dt, keys, projectiles, particles, enemies, can_shoot)
                game_manager.update(dt, enemies, player)

                # Update projectiles
                for p in list(projectiles):
                    p.update(dt)
                    if p.life <= 0:
                        try:
                            projectiles.remove(p)
                        except:
                            pass
                        continue

                    if p.owner == 'player':
                        # Hit enemies
                        for e in list(enemies):
                            if (e.pos - p.pos).length() <= 20:
                                e.take_damage(p.damage)
                                try:
                                    projectiles.remove(p)
                                except:
                                    pass
                                if e.hp <= 0:
                                    try:
                                        enemies.remove(e)
                                    except:
                                        pass
                                    player.coins += e.coin_value

                                    # 25% chance to drop mana
                                    if random.random() < 0.25:
                                        mana_drops.append(ManaDrop(e.pos.x, e.pos.y))
                                break
                    elif p.owner == 'enemy':
                        # Enemy projectiles hit player
                        if (player.pos - p.pos).length() <= 20:
                            if not (hasattr(player, 'fortress_timer') and player.fortress_timer > 0):
                                player.take_damage(p.damage)
                            try:
                                projectiles.remove(p)
                            except:
                                pass

                # Update enemies
                for e in list(enemies):
                    # ShooterEnemy needs access to projectiles list
                    if hasattr(e, 'shoot_timer'):
                        e.update(dt, player, projectiles)
                    else:
                        e.update(dt, player)
                    if e.hp <= 0 and e in enemies:
                        enemies.remove(e)
                        player.coins += e.coin_value
                        if random.random() < 0.25:
                            mana_drops.append(ManaDrop(e.pos.x, e.pos.y))

                # Update particles
                for part in list(particles):
                    part.update(dt)
                    if part.life <= 0:
                        try:
                            particles.remove(part)
                        except:
                            pass

                # Manage burn trail damage for arsonist
                if player.kind == 'arsonist':
                    for e in enemies:
                        for trail in player.burn_trails:
                            ppos, tt = trail
                            if (e.pos - Vector2(ppos)).length() < 18:
                                e.burn_timer = 2.0
                                e.burn_dps = 6.0

                # Mana drops pickup
                for md in list(mana_drops):
                    if md.update(dt, player):
                        try:
                            mana_drops.remove(md)
                        except:
                            pass

                # If wave completes, spawn shop chest and portal if not yet spawned
                if game_manager.wave_complete and shop_chest is None:
                    # Spawn portal at center of the (larger) map and place shop items below it
                    portal = Portal(pos=Vector2(WIDTH/2, HEIGHT/2))
                    shop_chest = ShopChest(pos=Vector2(WIDTH/2, HEIGHT/2 + 120))

                # Shop is now in-world (items are placed on tiles); no separate SHOP state

                # Portal interaction: entering portal progresses to next wave
                if portal and (player.pos - portal.pos).length() < portal.radius + player.radius:
                    game_manager.next_wave()
                    player.hp = min(player.max_hp, player.hp + 20)
                    player.mana = player.max_mana
                    shop_chest = None
                    portal = None
                    mana_drops.clear()
                    GAME_STATE = "PLAYING"

                # Update portal animation timer
                if portal:
                    portal.update(dt)
            
            # Draw game
            WIN.fill((26,22,24))
            
            # Grid background
            for gx in range(0, WIDTH, 48):
                pygame.draw.line(WIN, (20,18,20), (gx,0), (gx,HEIGHT))
            for gy in range(0, HEIGHT, 48):
                pygame.draw.line(WIN, (20,18,20), (0,gy), (WIDTH,gy))
            
            # Draw pickups
            for md in mana_drops:
                md.draw(WIN)
            
            # Draw entities
            for p in projectiles:
                p.draw(WIN)
            for e in enemies:
                e.draw(WIN)
            for part in particles:
                part.draw(WIN)
            if portal:
                portal.draw(WIN)
            if shop_chest:
                # draw shop items, coin counter, and chest UI in-world
                draw_shop_ui(WIN, player, shop_chest)
            if player.hp > 0:
                player.draw(WIN)
            
            draw_hud(WIN, player, game_manager)
            
            # Controls reminder
            WIN.blit(SMALLFONT.render("Controls: WASD move • Mouse fire • E use skill", True, (180,180,180)), (16, 16))
            
            if player.hp <= 0:
                death_text = BIGFONT.render("You died! Press R to restart", True, (255,50,50))
                WIN.blit(death_text, (WIDTH//2 - 200, HEIGHT//2))
        
        # Note: shop is drawn in-world during PLAYING state. No separate SHOP overlay.
        
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    main()
