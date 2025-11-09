class Skill:
    def __init__(self, name, cooldown, energy_cost):
        self.name = name
        self.cooldown = cooldown
        self.energy_cost = energy_cost
        self.timer = 0.0

    def ready(self):
        return self.timer <= 0

    def trigger(self):
        self.timer = self.cooldown

    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt