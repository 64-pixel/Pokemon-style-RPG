import pygame
from settings import *

class EvolutionScreen:
    def __init__(self, old_name, new_name, front_surfs, bg_surface):
        self.old_name = old_name
        self.new_name = new_name
        self.old_image = front_surfs[old_name]
        self.new_image = front_surfs[new_name]
        self.bg_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.bg_surface.fill((0,0,0))

        self.font = pygame.font.Font(None, 42)
        self.big_font = pygame.font.Font(None, 64)

        self.phase = 'intro'
        self.elapsed = 0
        self.finished = False

        self.old_image = pygame.transform.smoothscale(self.old_image, (280,280))
        self.new_image = pygame.transform.smoothscale(self.new_image, (280,280))

    def update(self,dt):
        self.elapsed += dt

        if self.phase == 'intro':
            if self.elapsed >= 2:
                self.phase = 'evolving'
                self.elapsed = 0

        elif self.phase == 'evolving':
            if self.elapsed >= 2.5:
                self.phase = 'complete'
                self.elapsed = 0

    def handle_event(self, event):
        if self.phase == 'complete' and event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.finished = True

    def draw(self, surface):
        surface.blit(self.bg_surface, (0,0))

        if self.phase == 'intro':
            text = self.font.render(f'What? {self.old_name} is evolving!', True, (255,255,255))
            surface.blit(text,text.get_rect(center=(640,130)))
            surface.blit(self.old_image, self.old_image.get_rect(center=(640,390)))

        elif self.phase == 'evolving':
            text = self.font.render(f'{self.old_name} is evolving...', True, (255,255,255))
            surface.blit(text, text.get_rect(center=(640,130)))

            if int(self.elapsed * 8) % 2 == 0:
                surface.blit(self.old_image, self.old_image.get_rect(center=(640,390)))

        elif self.phase == 'complete':
            text = self.font.render(f'{self.old_name} evolved into {self.new_name}!', True, (255,255,255))
            surface.blit(text, text.get_rect(center=(640,130)))
            surface.blit(self.new_image, self.new_image.get_rect(center=(640,390)))
            hint = self.font.render('Press ENTER to continue', True, (255,255,255))
            surface.blit(hint, hint.get_rect(center=(640,620)))