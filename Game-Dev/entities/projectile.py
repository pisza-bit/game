from pygame import Vector2
import pygame

class Projectile:
    def __init__(self, pos, vel, owner='enemy', life=3.0, damage=5, color=(255,255,255)):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.life = life
        self.owner = owner
        self.damage = damage
        self.color = color
        self.radius = 5

    def update(self, dt):
        self.pos += self.vel * dt
        self.life -= dt

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.pos.x), int(self.pos.y)), self.radius)