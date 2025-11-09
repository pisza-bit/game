from pygame import Vector2
import pygame
import math
from systems.weapon import WEAPONS, MeleeWeapon, Charge
from systems.armor import ARMORS
from systems.skill import Skill
from utils.utils import load_sprite
from entities.particles import ParticleRing, ParticleShield

class Player:
    WIDTH = 1280
    HEIGHT = 960

    def __init__(self, x, y, kind):
        self.pos = Vector2(x, y)
        self.speed = 160
        self.width = 80
        self.height = 88
        self.radius = 24
        self.kind = kind
        self.load_assets()

        # Base stats
        if self.kind == 'arsonist':
            self.max_hp = 60
            self.max_mana = 100
            self.skill = Skill("Phantom Dash", cooldown=7.0, energy_cost=0)
            self.burn_trails = []
        elif self.kind == 'siren':
            self.max_hp = 50
            self.max_mana = 120
            self.skill = Skill("Resonance Cry", cooldown=8.0, energy_cost=0)
        elif self.kind == 'aegis':
            self.max_hp = 80
            self.max_mana = 80
            self.skill = Skill("Fortress Mode", cooldown=11.0, energy_cost=0)
            self.fortress_timer = 0.0

        self.hp = self.max_hp
        self.mana = self.max_mana
        self.coins = 100
        
        # Equipment
        self.weapon = WEAPONS["Shotgun"]
        self.armor = ARMORS["None"]
        
        # Invulnerability flash timer
        self.invuln = 0.0
        self.max_invuln = 0.5  # used for fading intensity

    def load_assets(self):
        if self.kind == 'arsonist':
            self.sprite = load_sprite("arsonist.png", (200,50,30))
        elif self.kind == 'siren':
            self.sprite = load_sprite("siren.png", (100,50,180))
        elif self.kind == 'aegis':
            self.sprite = load_sprite("aegis42.png", (80,110,200))

    def update(self, dt, keys, projectiles, particles, enemies=None, can_shoot=True):
        # Movement
        move = Vector2(0,0)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move.x = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move.x = 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move.y = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move.y = 1
        if move.length_squared() > 0:
            move = move.normalize()
        self.pos += move * self.speed * dt

        # Clamp to screen
        self.pos.x = max(30, min(self.WIDTH-30, self.pos.x))
        self.pos.y = max(30, min(self.HEIGHT-30, self.pos.y))

        # Aim direction
        mx, my = pygame.mouse.get_pos()
        aim_dir = Vector2(mx, my) - self.pos
        if aim_dir.length() < 10:
            aim_dir = Vector2(1, 0)
        else:
            aim_dir = aim_dir.normalize()

        self.weapon.update(dt)

        # Melee weapon continuous hit check
        if isinstance(self.weapon, MeleeWeapon):
            self.weapon.check_hit(self.pos, aim_dir, enemies)

    
        # Handle melee/ranged and chargeable weapons
        mouse_pressed = pygame.mouse.get_pressed()[0]

        if isinstance(self.weapon, Charge):
            if mouse_pressed and not self.weapon.is_charging and not self.weapon.whirlwind_active:
                self.weapon.start_charge()
            elif not mouse_pressed and self.weapon.is_charging:
                self.weapon.release(self, self.pos, aim_dir, projectiles)
        else:
            if can_shoot and mouse_pressed:
                if self.weapon.can_fire(self.mana):
                    self.weapon.fire(self, self.pos, aim_dir, projectiles)
                    self.mana -= self.weapon.mana_cost


        # Skill and status updates
        self.skill.update(dt)
        if self.kind == 'arsonist':
            for t in list(self.burn_trails):
                t[1] -= dt
                if t[1] <= 0:
                    self.burn_trails.remove(t)
        if self.kind == 'aegis' and hasattr(self, 'fortress_timer') and self.fortress_timer > 0:
            self.fortress_timer -= dt

        # Invulnerability timer
        if self.invuln > 0:
            self.invuln = max(0, self.invuln - dt)

    def use_skill(self, projectiles, enemies, particles):
        if not self.skill.ready():
            return False, "Skill cooling"
        if self.mana < self.skill.energy_cost:
            return False, "Not enough mana"
        
        self.mana -= self.skill.energy_cost
        self.skill.trigger()

        if self.kind == 'arsonist':
            mx, my = pygame.mouse.get_pos()
            dirv = Vector2(mx, my) - self.pos
            dirv = dirv.normalize() if dirv.length() > 1 else Vector2(1,0)
            self.pos += dirv * 120
            for i in range(4):
                p = Vector2(self.pos.x - dirv.x*(i*14), self.pos.y - dirv.y*(i*14))
                self.burn_trails.append([p, 3.0])
            return True, "Dashed"
        
        elif self.kind == 'siren':
            radius = 120
            for e in enemies:
                if (e.pos - self.pos).length() <= radius:
                    e.stun(2.0)
                    e.defense_debuff = 0.10
                    e.def_debuff_timer = 3.5
            particles.append(ParticleRing(self.pos, radius, life=0.6))
            return True, "Resonated"
        
        elif self.kind == 'aegis':
            self.fortress_timer = 3.0
            particles.append(ParticleShield(self.pos, life=3.0))
            return True, "Fortified"
        
        return True, "OK"

    def take_damage(self, amount):
        if self.invuln > 0:
            return
        effective = max(1, amount - self.armor.defense)
        self.hp -= effective
        self.invuln = self.max_invuln
        if self.hp <= 0:
            self.hp = 0

    def draw(self, surf):
        # Fortress dome for Aegis
        if self.kind == 'aegis' and getattr(self, 'fortress_timer', 0) > 0:
            r = 72
            s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (80,140,255,80), (r,r), r)
            surf.blit(s, (self.pos.x - r, self.pos.y - r - 10))
        
        sprite_rect = self.sprite.get_rect(center=(self.pos.x, self.pos.y - 6))
        surf.blit(self.sprite, sprite_rect)
        
        # Aim direction and weapon
        mx, my = pygame.mouse.get_pos()
        aim_dir = Vector2(mx, my) - self.pos
        if aim_dir.length() > 10:
            aim_dir = aim_dir.normalize()
            aim_end = self.pos + aim_dir * 30

            if isinstance(self.weapon, MeleeWeapon):
                try:
                    self.weapon.draw_swing(surf, self.pos, aim_dir)
                except Exception:
                    pass

            if hasattr(self.weapon, 'sprite') and self.weapon.sprite:
                hand_offset = 20
                side_offset = 10
                perp_dir = Vector2(-aim_dir.y, aim_dir.x)
                weapon_pos = self.pos + aim_dir * hand_offset + perp_dir * side_offset
                angle = math.degrees(math.atan2(aim_dir.y, aim_dir.x))
                rotated = pygame.transform.rotate(self.weapon.sprite, -angle)
                rect = rotated.get_rect(center=weapon_pos)
                surf.blit(rotated, rect)
            else:
                pygame.draw.line(surf, (150, 150, 150), self.pos, aim_end, 2)
        
        # ✅ Invulnerability flash (smooth fade-out)
        if self.invuln > 0:
            s = pygame.Surface(sprite_rect.size, pygame.SRCALPHA)
            alpha = int(150 * (self.invuln / self.max_invuln))  # 0–150 range for nice brightness
            s.fill((255, 255, 255, alpha))
            surf.blit(s, sprite_rect.topleft)

        # 🔥 Burn trails (for Arsonist)
        if self.kind == 'arsonist':
            for p, tt in self.burn_trails:
                alpha = max(0, min(255, int(255 * (tt / 3.0))))
                s = pygame.Surface((18,18), pygame.SRCALPHA)
                pygame.draw.circle(s, (255,120,20,alpha), (9,9), 9)
                surf.blit(s, (p[0]-9, p[1]-9))
        
        # Draw weapon-specific visuals
        if isinstance(self.weapon, Charge):
            self.weapon.draw_charge_indicator(surf, self.pos)
            self.weapon.draw_whirlwind(surf, self.pos)

