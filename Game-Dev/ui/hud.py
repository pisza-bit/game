import pygame

def draw_hud(surf, player, game_manager):
    WIDTH = surf.get_width()
    HEIGHT = surf.get_height()
    FONT = pygame.font.SysFont("Consolas", 18)
    BIGFONT = pygame.font.SysFont("Consolas", 28)
    SMALLFONT = pygame.font.SysFont("Consolas", 14)
    
    # Player stats panel
    x, y = 16, HEIGHT - 120
    pygame.draw.rect(surf, (0,0,0,180), (x-2, y-2, 300, 100))
    
    # HP bar
    pygame.draw.rect(surf, (60,60,60), (x, y, 200, 16))
    hp_w = int(200 * (player.hp/player.max_hp)) if player.max_hp > 0 else 0
    pygame.draw.rect(surf, (200,40,40), (x, y, hp_w, 16))
    surf.blit(FONT.render(f"HP: {int(player.hp)}/{player.max_hp}", True, (255,255,255)), (x+4, y-2))
    
    # Mana bar
    y += 22
    pygame.draw.rect(surf, (60,60,60), (x, y, 200, 14))
    mana_w = int(200 * (player.mana/player.max_mana)) if player.max_mana > 0 else 0
    pygame.draw.rect(surf, (70,170,240), (x, y, mana_w, 14))
    surf.blit(FONT.render(f"Mana: {int(player.mana)}/{player.max_mana}", True, (255,255,255)), (x+4, y-2))
    
    # Equipment info
    y += 20
    surf.blit(SMALLFONT.render(f"Weapon: {player.weapon.name}", True, (255,255,255)), (x, y))
    y += 16
    surf.blit(SMALLFONT.render(f"Armor: {player.armor.name} (+{player.armor.defense})", True, (255,255,255)), (x, y))
    y += 16
    surf.blit(SMALLFONT.render(f"Coins: {player.coins}", True, (255,215,0)), (x, y))
    
    # Skill cooldown
    y += 20
    pygame.draw.rect(surf, (30,30,30), (x, y, 200, 16))
    cd = max(0, player.skill.timer)
    cd_w = int(200 * (1 - cd / player.skill.cooldown)) if player.skill.cooldown > 0 else 200
    pygame.draw.rect(surf, (200,160,40), (x, y, cd_w, 16))
    skill_status = 'Ready' if player.skill.ready() else f'CD:{cd:.1f}s'
    surf.blit(SMALLFONT.render(f"Skill: {player.skill.name} ({skill_status})", True, (255,255,255)), (x+4, y-2))
    
    # Wave info (top right)
    wave_text = BIGFONT.render(f"Wave {game_manager.wave_num}", True, (255,255,255))
    surf.blit(wave_text, (WIDTH - 200, 20))
    
    timer_text = FONT.render(f"Time: {max(0, int(game_manager.round_timer))}s", True, (255,255,255))
    surf.blit(timer_text, (WIDTH - 200, 50))
    
    # We'll display spawned/enemy count differently below
    surf.blit(FONT.render(f"To spawn: {game_manager.enemies_to_spawn - game_manager.enemies_spawned}", True, (255,255,255)), (WIDTH - 200, 75))