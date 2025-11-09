from pygame import Vector2
import pygame
import math

class ParticleRing:
    def __init__(self, pos, radius, life=0.7):
        self.pos = Vector2(pos)
        self.radius = radius
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt

    def draw(self, surf):
        if self.life <= 0: 
            return
        alpha = int(255 * (self.life / self.max_life))
        s = pygame.Surface((self.radius*2, self.radius*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (200,200,255, alpha//2), (self.radius, self.radius), int(self.radius))
        surf.blit(s, (self.pos.x - self.radius, self.pos.y - self.radius - 8))

class ParticleShield:
    def __init__(self, pos, life=3.0):
        self.pos = Vector2(pos)
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt

    def draw(self, surf):
        if self.life <= 0: 
            return
        r = 72
        alpha = int(200 * (self.life / self.max_life))
        s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (120,220,255, alpha//2), (r,r), r)
        surf.blit(s, (self.pos.x - r, self.pos.y - r - 10))