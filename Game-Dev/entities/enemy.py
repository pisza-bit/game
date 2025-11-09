from pygame import Vector2
import random
import pygame
import math
from entities.projectile import Projectile

class Enemy:
    """Base enemy class with shared functionality"""
    def __init__(self, x, y, wave_num=1):
        self.pos = Vector2(x, y)
        self.speed = random.uniform(30 + wave_num*5, 60 + wave_num*10)
        self.max_hp = random.randint(8 + wave_num*3, 15 + wave_num*5)
        self.hp = self.max_hp
        self.damage = 3 + wave_num
        self.coin_value = random.randint(5, 15) + wave_num*2
        self.size = 24
        self.hit_flash = 0  # Timer for hit feedback
        self.attack_timer = 0.0
        self.stunned = 0.0
        self.defense_debuff = 0.0
        self.def_debuff_timer = 0.0
        self.burn_timer = 0.0
        self.burn_dps = 0.0
        self.color = (120, 30, 30)  # Default red color
    

    def update(self, dt, player):
        if self.hit_flash > 0:
            self.hit_flash -= dt
            
        if self.stunned > 0:
            self.stunned -= dt
            return
            
        # Chase player
        dirv = player.pos - self.pos
        if dirv.length() > 1:
            self.pos += dirv.normalize() * self.speed * dt
            
        self.attack_timer -= dt
        
        # Burn damage
        if self.burn_timer > 0:
            self.burn_timer -= dt
            self.hp -= self.burn_dps * dt
        
        # Defense debuff timer
        if self.def_debuff_timer > 0:
            self.def_debuff_timer -= dt
            if self.def_debuff_timer <= 0:
                self.defense_debuff = 0.0
        
        # Attack if close
        if dirv.length() < 30 and self.attack_timer <= 0:
            if not (hasattr(player, 'fortress_timer') and player.fortress_timer > 0):
                player.take_damage(self.damage)
            self.attack_timer = 1.0

    def stun(self, duration):
        self.stunned = duration

    def take_damage(self, amount):
        effective_damage = amount * (1 + self.defense_debuff)
        self.hp -= effective_damage
        self.hit_flash = 0.1  # Flash for 0.1 seconds when hit
        # (Numeric HP display removed) keep only hit flash / HP bar updates

    def draw(self, surf):
        r = pygame.Rect(0,0,self.size, self.size)
        r.center = (int(self.pos.x), int(self.pos.y))
        
        # Base color with hit flash
        color = self.color
        if self.hit_flash > 0:
            # Flash white when hit
            flash_amount = min(1.0, self.hit_flash * 10)
            color = tuple(min(255, c + int((255 - c) * flash_amount)) for c in color)
            self.hit_flash -= 1/60 
        
        pygame.draw.rect(surf, color, r, border_radius=6)
        # HP bar
        if self.hp < self.max_hp:
            hp_w = int((self.hp/self.max_hp) * self.size)
            pygame.draw.rect(surf, (0,0,0), (r.x, r.y-8, self.size, 4))
            pygame.draw.rect(surf, (0,200,50), (r.x, r.y-8, hp_w, 4))
        # Numeric HP text intentionally omitted; HP bar and hit flash show damage

class NormalEnemy(Enemy):
    """Basic enemy that chases the player"""
    def __init__(self, x, y, wave_num=1):
        super().__init__(x, y, wave_num)
        self.color = (120, 30, 30)  # Red
        self.speed *= 1.0  # Normal speed
        self.coin_value += 0  # Normal coins

class ChargerEnemy(Enemy):
    """Enemy that charges at player with burst of speed"""
    def __init__(self, x, y, wave_num=1):
        super().__init__(x, y, wave_num)
        self.color = (200, 60, 0)  # Orange
        self.speed *= 0.7  # Slower base speed
        self.charge_cooldown = 0.0
        self.charge_speed = self.speed * 4  # Fast charge speed
        self.is_charging = False
        self.charge_duration = 0.0
        self.coin_value += 5  # Extra coins for being tougher
        self.damage += 2  # More damage
        
    def update(self, dt, player):
        if self.stunned > 0:
            self.stunned -= dt
            return

        dirv = player.pos - self.pos
        dist = dirv.length()
        
        if dist > 1:
            dirv = dirv.normalize()
            
            # Charge attack logic
            if not self.is_charging and self.charge_cooldown <= 0 and dist < 200:
                self.is_charging = True
                self.charge_duration = 0.5  # Charge for 0.5 seconds
            
            if self.is_charging:
                self.charge_duration -= dt
                self.pos += dirv * self.charge_speed * dt
                if self.charge_duration <= 0:
                    self.is_charging = False
                    self.charge_cooldown = 2.0  # Cooldown before next charge
            else:
                self.pos += dirv * self.speed * dt
                self.charge_cooldown -= dt
        
        self.attack_timer -= dt
        
        # Handle burns and debuffs
        if self.burn_timer > 0:
            self.burn_timer -= dt
            self.hp -= self.burn_dps * dt
        
        if self.def_debuff_timer > 0:
            self.def_debuff_timer -= dt
            if self.def_debuff_timer <= 0:
                self.defense_debuff = 0.0
        
        # Attack if close
        if dist < 30 and self.attack_timer <= 0:
            if not (hasattr(player, 'fortress_timer') and player.fortress_timer > 0):
                player.take_damage(self.damage)
            self.attack_timer = 1.0

    def draw(self, surf):
        super().draw(surf)
        if self.is_charging:
            # Draw charge effect
            pygame.draw.circle(surf, (255, 200, 0, 128), 
                             (int(self.pos.x), int(self.pos.y)), 
                             self.size, 2)

class ShooterEnemy(Enemy):
    """Enemy that keeps distance and shoots projectiles"""
    def __init__(self, x, y, wave_num=1):
        super().__init__(x, y, wave_num)
        self.color = (30, 100, 180)  # Blue
        self.speed *= 1.3  
        self.shoot_timer = 0.0
        self.shoot_cooldown = 2.0
        self.preferred_distance = 200  # Try to maintain this distance
        self.projectile_speed = 300
        self.coin_value += 2  # Extra coins for being dangerous
        
        # Randomly choose between single shot (0) or burst shot (1)
        self.shooting_type = 1 if random.randint(0, 100) > 50 else 0
        # Burst shooters are more valuable and dangerous
        if self.shooting_type == 1:
            self.coin_value += 3
            self.preferred_distance = 50
            self.color = (55, 192, 172)
        
    def update(self, dt, player, projectiles):
        if self.stunned > 0:
            self.stunned -= dt
            return

        dirv = player.pos - self.pos
        dist = dirv.length()
        
        if dist > 1:
            dirv = dirv.normalize()
            
            # Move away if too close, towards if too far
            if dist < self.preferred_distance - 50:
                self.pos -= dirv * self.speed * dt
            elif dist > self.preferred_distance + 50:
                self.pos += dirv * self.speed * dt
        
        self.shoot_timer -= dt
        
        # Shoot at player
        if self.shoot_timer <= 0 and dist < 400:
            self.shoot_timer = self.shoot_cooldown
            
            if self.shooting_type == 0:
                # Single accurate shot
                projectiles.append(
                    Projectile(Vector2(self.pos), dirv * self.projectile_speed,
                             owner='enemy', damage=self.damage,
                             color=(60, 130, 255))
                )
            else:
                # Burst of shots with spread
                base_angle = math.atan2(dirv.y, dirv.x)
                spread = 15  # Degrees between shots
                num_shots = 3  # Number of projectiles in burst
                
                # Calculate spread offsets centered around base angle
                half = (num_shots - 1) / 2
                for i in range(num_shots):
                    angle_offset = (i - half) * math.radians(spread)
                    angle = base_angle + angle_offset
                    # Calculate direction vector from angle
                    shoot_dir = Vector2(math.cos(angle), math.sin(angle))
                    projectiles.append(
                        Projectile(Vector2(self.pos), shoot_dir * self.projectile_speed,
                                 owner='enemy', damage=self.damage * 0.8,  # Slightly less damage per burst shot
                                 color=(60, 130, 255))
                    )
        
        # Handle burns and debuffs
        if self.burn_timer > 0:
            self.burn_timer -= dt
            self.hp -= self.burn_dps * dt
        
        if self.def_debuff_timer > 0:
            self.def_debuff_timer -= dt
            if self.def_debuff_timer <= 0:
                self.defense_debuff = 0.0