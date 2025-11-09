import random

class GameManager:
    def __init__(self):
        self.wave_num = 1
        self.round_timer = 30.0  # 60 seconds per wave
        self.enemies_to_spawn = 10
        self.enemies_spawned = 0
        self.spawn_timer = 0.0
        self.wave_complete = False

    def update(self, dt, enemies, player):
        if self.wave_complete:
            return
            
        self.round_timer -= dt
        self.spawn_timer -= dt
        
        # Spawn enemies
        if self.enemies_spawned < self.enemies_to_spawn and self.spawn_timer <= 0:
            self.spawn_enemy(enemies, player)
            self.enemies_spawned += 1
            self.spawn_timer = random.uniform(0.5, 2.0)
        
        # Check wave completion
        if self.round_timer <= 0 or (self.enemies_spawned >= self.enemies_to_spawn and len(enemies) == 0):
            self.wave_complete = True
            enemies.clear()
            

    def spawn_enemy(self, enemies, player):
        from entities.enemy import NormalEnemy, ChargerEnemy, ShooterEnemy
        spawn_margin = 80
        side = random.choice(['left','right','top','bottom'])
        if side == 'left':
            x = -spawn_margin; y = random.uniform(0, player.HEIGHT)
        elif side == 'right':
            x = player.WIDTH + spawn_margin; y = random.uniform(0, player.HEIGHT)
        elif side == 'top':
            x = random.uniform(0, player.WIDTH); y = -spawn_margin
        else:
            x = random.uniform(0, player.WIDTH); y = player.HEIGHT + spawn_margin
            
        # Enemy type probabilities change with wave number
        if self.wave_num < 3:
            # Early waves: mostly normal enemies
            enemy_type = random.choices(
                [NormalEnemy, ChargerEnemy, ShooterEnemy],
                weights=[0.0, 0.2, 0.8]
            )[0]
        elif self.wave_num < 5:
            # Mid waves: introduce shooters
            enemy_type = random.choices(
                [NormalEnemy, ChargerEnemy, ShooterEnemy],
                weights=[0.6, 0.3, 0.1]
            )[0]
        else:
            # Later waves: balanced mix
            enemy_type = random.choices(
                [NormalEnemy, ChargerEnemy, ShooterEnemy],
                weights=[0.4, 0.3, 0.3]
            )[0]
            
        enemies.append(enemy_type(x, y, self.wave_num))

    def next_wave(self):
        self.wave_num += 1
        self.round_timer = 60.0
        self.enemies_to_spawn = 8 + self.wave_num * 3
        self.enemies_spawned = 0
        self.spawn_timer = 0.0
        self.wave_complete = False