from settings import *
from random import randint, random

class AttackAnimationSprite(pygame.sprite.Sprite):
    def __init__(self, target, frames, groups):
        super().__init__(groups)
        self.frames, self.frame_index = frames, 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_frect(center = target.rect.center)

    def update(self,dt):
        self.frame_index += 5 * dt
        if self.frame_index < len(self.frames):
            self.image = self.frames[int(self.frame_index)]
        else:
            self.kill()


class CriticalHitText(pygame.sprite.Sprite):
    def __init__(self, target, groups, is_opponent=False):
        super().__init__(groups)

        self.font = pygame.font.Font(None, 36)
        self.image = self.font.render('CRITICAL HIT!', True, '#ff3333')
        if is_opponent:
            self.rect = self.image.get_frect(midtop=(target.rect.centerx, target.rect.bottom + 5))
        else:
            self.rect = self.image.get_frect(midbottom=(target.rect.centerx, target.rect.bottom - 10))

        self.timer = 1.0
        self.start_y = self.rect.y

    def update(self, dt):
        self.timer -= dt
        self.rect.y = self.start_y - (1 - self.timer) * 20

        if self.timer <= 0:
            self.kill()

class HealingEffect(pygame.sprite.Sprite):
    def __init__(self, target, groups):
        super().__init__(groups)

        self.image = pygame.Surface((target.rect.width + 80, target.rect.height + 80), pygame.SRCALPHA)
        self.rect = self.image.get_frect(center=target.rect.center)

        self.timer = 1.0
        self.particles = []

        for _ in range(20):
            x = randint(0, self.image.get_width())
            y = randint(0, self.image.get_height())
            self.particles.append([x,y, randint(2,5)])

    def update(self, dt):
        self.timer -= dt
        self.image.fill((0,0,0,0))

        for particle in self.particles:
            particle[1] -= 40 * dt

            pygame.draw.circle(self.image,(50, 255, 100, max(0, int(255 * self.timer))),(int(particle[0]), int(particle[1])),particle[2])

        if self.timer <= 0:
            self.kill()

class PoisonEffect(pygame.sprite.Sprite):
    def __init__(self, target, groups):
        super().__init__(groups)

        self.image = pygame.Surface((target.rect.width + 80, target.rect.height + 80), pygame.SRCALPHA)
        self.rect = self.image.get_frect(center=target.rect.center)

        self.timer = 1.5
        self.particles = []

        for _ in range(25):
            x = randint(0, self.image.get_width())
            y = randint(0, self.image.get_height())
            self.particles.append([x,y,randint(3,6), randint(-15,15)])

    def update(self, dt):
        self.timer -= dt
        self.image.fill((0,0,0,0))

        for particle in self.particles:
            particle[1] -= 30 * dt
            particle[0] += particle[3] * dt

            pygame.draw.circle(self.image,(180, 50, 255, max(0, int(255 * self.timer / 1.5))),(int(particle[0]), int(particle[1])),particle[2])

            if self.timer <=0:
                self.kill()