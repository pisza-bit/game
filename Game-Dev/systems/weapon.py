from pygame import Vector2
import math
import pygame
from entities.projectile import Projectile

class Weapon:
    def __init__(self, name, damage, fire_rate, mana_cost, projectile_count=1, spread=0, color=(255,255,0)):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate  # time between shots
        self.mana_cost = mana_cost  
        self.projectile_count = projectile_count
        self.spread = spread  # degrees
        self.color = color
        self.timer = 0.0
        # Deferred sprite loading: store candidates and load lazily to avoid
        # calling pygame.convert_alpha() before display is initialized.
        self.sprite = None
        base = name.replace(' ', '_').lower()
        self._sprite_candidates = [
            f"assets/weapons/{name}.png",
            f"assets/weapons/{base}.png",
            f"assets/{name}.png",
            f"assets/{base}.png",
        ]

    def ensure_sprite(self):
        """Load the weapon sprite if not already loaded. Safe to call after
        pygame.display has been initialized (we call this from draw/update).
        """
        if self.sprite is not None:
            return
        # Prefer letting utils.load_sprite resolve absolute/relative candidate
        # paths (it uses the project's ASSETS_DIR). This avoids relying on the
        # current working directory when checking os.path.exists here.
        from utils.utils import load_sprite as _load_sprite
        try:
            # Ask load_sprite to resolve by name first (it will return a
            # fallback surface if it can't find an on-disk image).
            self.sprite = _load_sprite(self.name, self.color, is_weapon=True)
            return
        except Exception as e:
            # If that fails for some reason, try the explicit candidates as
            # a secondary measure (still delegating actual loading to
            # load_sprite so it benefits from its path resolution logic).
            import os
            self.sprite = None
            for c in self._sprite_candidates:
                try:
                    if os.path.exists(c):
                        self.sprite = _load_sprite(c, self.color, is_weapon=True)
                        if self.sprite:
                            return
                except Exception:
                    self.sprite = None
                    continue
            # Final fallback: leave sprite as None. load_sprite normally
            # returns a simple placeholder when called, so higher-level
            # code will draw a fallback if necessary. Emit a diagnostic to
            # help debugging missing assets.
            print(f"Weapon.ensure_sprite: failed to load sprite for {self.name}: {e}")

    def can_fire(self, player_mana):
        return self.timer <= 0 and player_mana >= self.mana_cost

    def fire(self, owner, player_pos, aim_dir, projectiles):
        if self.projectile_count == 1:
            pos = player_pos + aim_dir * 25
            projectiles.append(Projectile(pos, aim_dir * 400, owner='player', 
                                    damage=self.damage, color=self.color))
        else:
            base_angle = math.atan2(aim_dir.y, aim_dir.x)
            half = self.projectile_count // 2
            for i in range(self.projectile_count):
                offset = (i - half) * math.radians(self.spread)
                angle = base_angle + offset
                dir_vec = Vector2(math.cos(angle), math.sin(angle))
                pos = player_pos + dir_vec * 25
                projectiles.append(Projectile(pos, dir_vec * 400, owner='player',
                                        damage=self.damage, color=self.color))
        self.timer = self.fire_rate

    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt

class MeleeWeapon(Weapon):
    def __init__(self, name, damage, fire_rate, mana_cost, swing_arc=90, range=60, color=(255,255,255), aoe=True):
        super().__init__(name, damage, fire_rate, mana_cost, color=color)
        self.swing_arc = swing_arc  # Degrees of swing arc
        self.range = range  # Range of the swing
        # If aoe is True the melee attack hits any enemy within `range` (circular AoE).
        # If False, the weapon uses an arc-based sweep.
        self.aoe = aoe
        self.swing_progress = 0  # 0 to 1, used for animation
        self.is_swinging = False
        self.swing_speed = 1 / fire_rate  # Complete swing during fire_rate
        self.hit_enemies = set()  # Track enemies hit in current swing
        
    def fire(self, owner, player_pos, aim_dir, projectiles):
    # Start swing animation
        self.is_swinging = True
        self.swing_progress = 0
        self.hit_enemies.clear()
        self.locked_dir = aim_dir.normalize()  # store direction
        self.timer = self.fire_rate

        
    def update(self, dt):
        super().update(dt)
        if self.is_swinging:
            self.swing_progress += dt * self.swing_speed
            if self.swing_progress >= 1:
                self.is_swinging = False
                self.swing_progress = 0
                self.hit_enemies.clear()
    
    def check_hit(self, player_pos, aim_dir, enemies):
        if not self.is_swinging:
            return

        # Use the locked direction from swing start
        aim_dir = getattr(self, "locked_dir", aim_dir)

        base_angle = math.atan2(aim_dir.y, aim_dir.x)
        half_arc = math.radians(self.swing_arc / 2)
        progress_rad = math.radians(self.swing_arc) * self.swing_progress
        current_angle = base_angle - half_arc + progress_rad

        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue
            to_enemy = enemy.pos - player_pos
            dist = to_enemy.length()
            if dist <= self.range:
                angle_to_enemy = math.atan2(to_enemy.y, to_enemy.x)
                angle_diff = (angle_to_enemy - current_angle + math.pi) % (2 * math.pi) - math.pi
                if abs(angle_diff) <= math.radians(self.swing_arc / 3):
                    enemy.take_damage(self.damage)
                    enemy.hit_flash = 0.15
                    self.hit_enemies.add(enemy)

    
    def draw_swing(self, surf, player_pos, aim_dir):
        """Draw the swing animation"""
        # Always show attack range circle (semi-transparent)
        range_surf = pygame.Surface((self.range * 2, self.range * 2), pygame.SRCALPHA)
        pygame.draw.circle(range_surf, (*self.color, 30), 
                         (self.range, self.range), self.range, 2)
        surf.blit(range_surf, 
                 (player_pos.x - self.range, player_pos.y - self.range))
        
        if not self.is_swinging:
            return
            
        # Calculate arc angles
        base_angle = math.atan2(aim_dir.y, aim_dir.x)
        half_arc = math.radians(self.swing_arc / 2)
        progress_rad = math.radians(self.swing_arc) * self.swing_progress
        start_angle = base_angle - half_arc + progress_rad
        
        # Draw swing arc
        arc_points = []
        steps = 12
        for i in range(steps):
            t = i / (steps - 1)
            angle = start_angle - (half_arc * t)
            x = player_pos.x + math.cos(angle) * self.range
            y = player_pos.y + math.sin(angle) * self.range
            arc_points.append((x, y))
            
        if len(arc_points) > 1:
            # Draw trail with fading alpha
            for i in range(len(arc_points) - 1):
                alpha = int(255 * (1 - i/steps))
                pygame.draw.line(surf, (*self.color, alpha), 
                               arc_points[i], arc_points[i+1], 3)

# Spear subclass with thrust behavior
class Spear(MeleeWeapon):
    """Spear behaves like a melee weapon but also thrusts the wielder
    forward a small distance when fired (short lunge)."""
    def __init__(self, name, damage, fire_rate, mana_cost, swing_arc=60, range=140, color=(180,180,100), thrust_distance=36):
        # Spear behaves like a directed weapon (not AoE)
        super().__init__(name, damage, fire_rate, mana_cost, swing_arc=swing_arc, range=range, color=color, aoe=False)
        self.thrust_distance = thrust_distance

    def fire(self, owner, player_pos, aim_dir, projectiles):
        # Perform normal melee fire (starts swing)
        super().fire(owner, player_pos, aim_dir, projectiles)
        # Move the owner forward a bit in the aim direction (thrust)
        try:
            if hasattr(owner, 'pos'):
                owner.pos += aim_dir * self.thrust_distance
        except Exception:
            # Be conservative - don't crash game if owner lacks pos
            pass

class Charge(MeleeWeapon):
    """Axe that can be charged to perform a spinning multi-hit attack."""
    def __init__(self, name="Battle Axe", damage=25, fire_rate=0.8, mana_cost=5, swing_arc=90, range=110, color=(220,100,100)):
        super().__init__(name, damage, fire_rate, mana_cost, swing_arc, range, color=color, aoe=False)
        self.is_charging = False
        self.charge_time = 0.0
        self.max_charge = 3.0  # seconds
        self.whirlwind_duration = 1.0  # total time for 3 full spins
        self.whirlwind_time = 0.0
        self.spin_speed = 2 * math.pi  # radians per second (~3 rotations)
        self.whirlwind_active = False

    def start_charge(self):
        """Called when attack button is pressed."""
        if not self.is_charging and not self.whirlwind_active:
            self.is_charging = True
            self.charge_time = 0.0

    def release(self, owner, player_pos, aim_dir, projectiles):
        """Called when attack button is released."""
        if not self.is_charging:
            return
        self.is_charging = False

        if self.charge_time >= 2.5:
            # Trigger whirlwind attack
            self.whirlwind_duration = 1.5  
            self.whirlwind_active = True
            self.whirlwind_time = 0.0
            self.hit_enemies.clear()

        if self.charge_time >= 1.0:
            # Trigger whirlwind attack
            self.whirlwind_active = True
            self.whirlwind_time = 0.0
            self.hit_enemies.clear()
        else:
            # Normal slower swing (like sword but slower)
            self.fire_rate = 1.0
            super().fire(owner, player_pos, aim_dir, projectiles)
        
        self.charge_time = 0.0

    def update(self, dt):
        """Update charge and whirlwind timers."""
        super().update(dt)

        if self.is_charging:
            self.charge_time = min(self.charge_time + dt, self.max_charge)

        if self.whirlwind_active:
            self.whirlwind_time += dt
            if self.whirlwind_time >= self.whirlwind_duration:
                self.whirlwind_active = False
                self.hit_enemies.clear()

    def check_hit(self, player_pos, aim_dir, enemies):
        """Damage enemies during whirlwind or normal swing."""
        if self.whirlwind_active:
            for enemy in enemies:
                if (enemy.pos - player_pos).length() <= self.range:
                    enemy.take_damage(self.damage)
                    enemy.hit_flash = 0.1
            return
        super().check_hit(player_pos, aim_dir, enemies)

    def draw_charge_indicator(self, surf, player_pos):
        """Draws a charge bar above the player."""
        if not self.is_charging:
            return
        width, height = 60, 8
        charge_ratio = self.charge_time / self.max_charge
        filled = int(width * charge_ratio)
        bar_x = player_pos.x - width // 2
        bar_y = player_pos.y - 60

        pygame.draw.rect(surf, (50, 50, 50), (bar_x, bar_y, width, height))
        pygame.draw.rect(surf, (255, 100, 0), (bar_x, bar_y, filled, height))
        pygame.draw.rect(surf, (255, 255, 255), (bar_x, bar_y, width, height), 2)

    def draw_whirlwind(self, surf, player_pos):
        """Visualize the spinning whirlwind attack."""
        if not self.whirlwind_active:
            return
        angle = self.whirlwind_time * self.spin_speed
        for i in range(6):
            a = angle + (i * math.pi / 3)
            x = player_pos.x + math.cos(a) * self.range
            y = player_pos.y + math.sin(a) * self.range
            pygame.draw.circle(surf, (*self.color, 100), (int(x), int(y)), 12)

# Weapon definitions
WEAPONS = {
    # Ranged weapons
    "Basic Gun": Weapon("Basic Gun", 8, 0.3, 2, color=(255,200,0)),
    "Shotgun": Weapon("Shotgun", 6, 0.8, 8, projectile_count=5, spread=15, color=(255,100,0)),
    "Machine Gun": Weapon("Machine Gun", 5, 0.1, 1, color=(255,255,100)),
    "Laser Rifle": Weapon("Laser Rifle", 12, 0.4, 5, color=(0,255,255)),
    "Rocket Launcher": Weapon("Rocket Launcher", 25, 1.2, 15, color=(255,0,0)),
    
    # Melee weapons
    "Iron Sword": MeleeWeapon("Iron Sword", 10, 0.4, 3, 
                             swing_arc=90, range=100, color=(200,200,220)),
    "Axe": Charge("Axe", 15, 0.8, 5, 
                             swing_arc=90, range=110, color=(220,100,100)),
    "Spear": Spear("Spear", 20, 0.5, 4, 
                     swing_arc=60, range=140, color=(180,180,100))
}

WEAPON_PRICES = {
    # Ranged weapons
    "Basic Gun": 0, 
    "Shotgun": 80, 
    "Machine Gun": 120, 
    "Laser Rifle": 150, 
    "Rocket Launcher": 250,
    
    # Melee weapons
    "Iron Sword": 100,
    "Battle Axe": 180,
    "Spear": 150
}