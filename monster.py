from settings import *
from random import sample
from math import sin, pi

class Creature:
    def get_data(self, name, health_mult = 1):
        self.element = MONSTER_DATA[name]['element']
        self._health = self.max_health = round(MONSTER_DATA[name]['health'] * health_mult)
        self.abilities = sample(list(ABILITIES_DATA.keys()), 4)
        self.name = name
        self.status = None
        self.status_immunity = 0
        self.defeated_opponents = 0

        self.special_ability = SPECIAL_ABILITIES.get(self.name)
        self.special_cooldown = 0
        self.special_cooldown_max = self.special_ability['cooldown'] if self.special_ability else 0

        self.power_boost = False
        self.shield_active = False

    def setup_motion(self, direction):
        self.base_pos = pygame.Vector2(self.rect.center)
        self.direction = direction
        self.lunge_time = None
        self.hit_time = None

    def lunge(self):
        self.lunge_time = 0

    def hit(self):
        self.hit_time = 0

    def apply_status(self, status):
        if status not in STATUS_EFFECTS or self.status is not None:
            return False
        if self.status_immunity > 0:
            return False
        self.status = {'name': status, 'turns': STATUS_EFFECTS[status]['duration']}
        return True

    def use_special_ability(self, target):
        if not self.special_ability or self.special_cooldown > 0:
            return False

        effect = self.special_ability['effect']

        if effect == 'power':
            self.power_boost = True
        elif effect == 'shield':
            self.shield_active = True
        elif effect == 'heal':
            self.health += self.special_ability['amount']
        elif effect == 'poison':
            target.apply_status('poison')

        self.special_cooldown = self.special_cooldown_max
        return True

    def get_special_image(self):
        if not self.power_boost:
            return self.image

        image = self.image.copy()

        for y in range(image.get_height()):
            for x in range(image.get_width()):
                color = image.get_at((x,y))

                if color.a > 0:
                    if (x + y) % 2 == 0:
                        image.set_at((x,y), (120, 0, 0, color.a))
                    else:
                        image.set_at((x,y), (190, 0, 0, color.a))

        return image

    def get_shield_active(self):
        return self.shield_active

    def get_shield_image(self):
        shield = pygame.Surface((self.rect.width + 80, self.rect.height + 80), pygame.SRCALPHA)

        pygame.draw.ellipse(shield, (50,255,100,65), shield.get_rect())

        pygame.draw.ellipse(shield, (80,255,130,180), shield.get_rect(),4)
        return shield

    def has_status(self, status):
        return self.status is not None and self.status['name'] == status

    def process_status(self):
        if self.status is None:
            if self.status_immunity >0:
                self.status_immunity -= 1
            return False

        status_data = STATUS_EFFECTS[self.status['name']]
        self.health -= status_data['damage']
        self.status['turns'] -= 1

        skip_turn = status_data['skip']

        if self.status['turns'] <= 0 or self.health <= 0:
            self.status = None
            self.status_immunity = 2
        return skip_turn

    def animate(self, dt):
        offset = pygame.Vector2()
        if self.lunge_time is not None:
            self.lunge_time += dt
            progress = self.lunge_time / 0.5
            if progress < 1:
                offset.x += sin(progress * pi) * 80 * self.direction
            else:
                self.lunge_time = None
        if self.hit_time is not None:
            self.hit_time += dt
            progress = self.hit_time / 0.5
            if progress < 1:
                offset.x += sin(progress * pi * 8) * 8 * (1 - progress)
            else:
                self.hit_time = None
        self.rect.center = self.base_pos + offset

    @property
    def health(self):
        return self._health

    @health.setter
    def health(self, value):
        self._health = min(self.max_health, max(0, value))


class Monster(pygame.sprite.Sprite, Creature):
    def __init__(self, name, surf):
        super().__init__()
        self.image = surf
        self.rect = self.image.get_frect(bottomleft=(100,WINDOW_HEIGHT))
        self.get_data(name)
        self.setup_motion(1)

    def update(self, dt):
        self.animate(dt)

    def __repr__(self):
        return f'{self.name}:{self.health} / {self.max_health}'

class Opponent(pygame.sprite.Sprite, Creature):
    def __init__(self, name, surf, groups, health_mult = 1):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom=(WINDOW_WIDTH - 250, 300))
        self.get_data(name, health_mult)
        self.setup_motion(-1)

    def update(self, dt):
        self.animate(dt)
