from settings import *
from random import sample, choice
from math import sin, pi
from attack import AttackAnimationSprite


class MenuMonster(pygame.sprite.Sprite):
    def __init__(self, surf, midbottom, direction, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom = midbottom)
        self.base_pos = pygame.Vector2(self.rect.center)
        self.direction = direction  
        self.lunge_time = None
        self.hit_time = None

    def lunge(self):
        self.lunge_time = 0

    def hit(self):
        self.hit_time = 0

    def update(self, dt):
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


class MainMenu:
    LEVEL_COLS = 5

    def __init__(self, back_surfs, front_surfs, bg_surfs, attack_frames, audio, on_select, start_page = 'main', save_data = None, simple_surfs=None):
        self.display_surface = pygame.display.get_surface()
        self.bg_surfs = bg_surfs
        self.attack_frames = attack_frames
        self.audio = audio
        self.on_select = on_select  
        self.save_data = save_data    
        self.back_surfs = back_surfs
        self.front_surfs = front_surfs
        self.simple_surfs = simple_surfs or {}

        self.difficulty = self.save_data.get('difficulty', 'easy')
       

        self.title_font = pygame.font.Font(None, 120)
        self.font = pygame.font.Font(None, 44)
        self.small_font = pygame.font.Font(None, 30)
        self.bestiary_names = [name for name in MONSTER_DATA if name in self.save_data['unlocked_monsters'] and name in self.simple_surfs and (name in self.front_surfs or name in self.back_surfs)]

        self.bestiary_index = 0

        initial_team = [name for name in self.save_data['player_monsters'] if name in self.save_data['unlocked_monsters']][:6]
        self.team = self.save_data.setdefault('team', initial_team)
        self.team = [name for name in self.team if name in self.bestiary_names][:6]
        self.save_data['team'] = self.team

        self.team_drag_name = None
        self.team_drag_from = None

        self.sprites = pygame.sprite.Group()

        names = [n for n in MONSTER_DATA if n in back_surfs and n in front_surfs]
        left_name, right_name = sample(names, 2)
        self.left = MenuMonster(back_surfs[left_name], (260, 640), 1, self.sprites)
        self.right = MenuMonster(front_surfs[right_name], (WINDOW_WIDTH - 250, 560), -1, self.sprites)

        self.time = 0

        self.buttons = ['Team','Levels', 'Settings', 'Score' ,'Bestiary','Quit']
        self.buttons_visible = False
        self.menu_time = 0
        self.index = 0
        self.level_index = min(self.save_data['unlocked_level'] - 1, LEVEL_COUNT - 1)
        self.page = start_page 
        self.volume = self.audio['music'].get_volume()




    def button_rect(self, i, slide = 0):
        rect = pygame.FRect(0, 0, 320, 70)
        rect.center = (WINDOW_WIDTH / 2, 220 + i * 90 + slide)
        return rect

    def levels_panel(self):
        rect = pygame.FRect(0, 0, 720, 470)
        rect.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        return rect

    def level_rect(self, i):
        panel = self.levels_panel()
        grid_width = self.LEVEL_COLS * 110 + (self.LEVEL_COLS - 1) * 20
        x0 = panel.centerx - grid_width / 2
        y0 = panel.top + 90
        col, row = i % self.LEVEL_COLS, i // self.LEVEL_COLS
        return pygame.FRect(x0 + col * 130, y0 + row * 130, 110, 110)

    def endless_rect(self):
        panel = self.levels_panel()
        return pygame.FRect(0,0,300,55).move_to(center=(panel.centerx, panel.bottom - 100))

    def easy_rect(self):
        panel = self.levels_panel()
        return pygame.FRect(0,0,180,55).move_to(midright=(self.endless_rect().left - 15, self.endless_rect().centery))

    def hard_rect(self):
        panel = self.levels_panel()
        return pygame.FRect(0,0,180,55).move_to(midleft=(self.endless_rect().right + 15, self.endless_rect().centery))

    def bestiary_panel(self):
        rect = pygame.FRect(0,0,1120,560)
        rect.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        return rect

    def bestiary_rect(self, i):
        panel = self.bestiary_panel()

        x0 = panel.left + 35
        y0 = panel.top + 105

        col = i % 4
        row = i // 4

        return pygame.FRect(x0 + col * 125, y0 + row * 110, 110, 100)

    def team_panel(self):
        rect = pygame.FRect(0,0,1120,560)
        rect.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        return rect

    def team_available_rect(self,i):
        panel = self.team_panel()
        x = panel.left + 25 + (i % 4) * 120
        y = panel.top + 105 + (i // 4) * 115
        return pygame.FRect(x,y,110,100)

    def team_slot_rect(self, i):
        panel = self.team_panel()
        x = panel.left + 565 + (i % 2) * 260
        y = panel.top + 105 + (i // 2) * 125
        return pygame.FRect(x,y,245,110)
    

    def input(self):
        keys = pygame.key.get_just_pressed()
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_just_pressed()[0]
        mouse_moved = pygame.mouse.get_rel() != (0, 0)
        confirm = keys[pygame.K_SPACE] or keys[pygame.K_RETURN]

        if not self.buttons_visible:
            if confirm or mouse_click:
                self.skip_intro()
            return

        if self.page == 'main':
            self.index = (self.index + int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])) % len(self.buttons)
            clicked = False
            for i in range(len(self.buttons)):
                if self.button_rect(i).collidepoint(mouse_pos) and self.menu_time > 1:
                    if mouse_moved:
                        self.index = i
                    if mouse_click:
                        self.index, clicked = i, True
            if confirm or clicked:
                self.select(self.buttons[self.index])

        elif self.page == 'team':
            if keys[pygame.K_ESCAPE]:
                self.page = 'main'

        elif self.page == 'levels':
            easy_clicked = self.easy_rect().collidepoint(mouse_pos) and mouse_click
            hard_clicked = self.hard_rect().collidepoint(mouse_pos) and mouse_click

            if easy_clicked:
                self.difficulty = 'easy'
                self.save_data['difficulty'] = 'easy'
                self.save_data['unlocked_level'] = self.save_data['easy_unlocked_level']
                self.save_data['completed_levels'] = self.save_data['easy_completed_levels'].copy()
                self.level_index = self.save_data['unlocked_level'] - 1
                self.on_select('difficulty', 'easy')
                return

            if hard_clicked:
                self.difficulty = 'hard'
                self.save_data['difficulty'] = 'hard'
                self.save_data['unlocked_level'] = self.save_data['hard_unlocked_level']
                self.save_data['completed_levels'] = self.save_data['hard_completed_levels'].copy()
                self.level_index = self.save_data['unlocked_level'] - 1
                self.on_select('difficulty', 'hard')
                return
            
            cols = self.LEVEL_COLS
            self.level_index = (self.level_index + int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])) % LEVEL_COUNT
            self.level_index = (self.level_index + cols * (int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP]))) % LEVEL_COUNT   
            endless_clicked = self.endless_rect().collidepoint(mouse_pos) and mouse_click

            if endless_clicked or keys[pygame.K_e]:
                self.on_select('endless')
                return

            clicked = False

            for i in range(LEVEL_COUNT):
                if self.level_rect(i).collidepoint(mouse_pos):
                    if mouse_moved:
                        self.level_index = i
                    if mouse_click and i < self.save_data['unlocked_level']:
                        self.level_index = i
                        clicked = True

            if (confirm or clicked) and self.level_index < self.save_data['unlocked_level']:
                self.on_select('play', self.level_index + 1)
                return
            if keys[pygame.K_ESCAPE]:
                self.page = 'main'

        elif self.page == 'bestiary':
            mouse_pos = pygame.mouse.get_pos()

            for i in range(len(self.bestiary_names)):
                if self.bestiary_rect(i).collidepoint(mouse_pos):
                    if mouse_moved:
                        self.bestiary_index = i
                    if mouse_click:
                        self.bestiary_index = i

            if keys[pygame.K_ESCAPE]:
                self.page = 'main'
            

            

        elif self.page == 'settings':
            change = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
            if change:
                self.volume = min(1, max(0, round(self.volume + change * 0.1, 1)))
                for name in ('music', 'menu_music'):
                    if name in self.audio:
                        self.audio[name].set_volume(self.volume)
                        self.on_select('volume', self.volume)
            if keys[pygame.K_ESCAPE]:
                self.page = 'main'

        elif self.page == 'score':
            if keys[pygame.K_ESCAPE]:
                self.page = 'main'

    def select(self, name):
        match name:
            case 'Team': self.page = 'team'
            case 'Levels': self.page = 'levels'
            case 'Settings': self.page = 'settings'
            case 'Score': self.page = 'score'
            case 'Bestiary': 
                self.page = 'bestiary' 
                self.bestiary_index = 0
            case 'Quit': self.on_select('quit')

    def handle_event(self, event):
        if self.page != 'team':
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            for i,name in enumerate(self.bestiary_names):
                if self.team_available_rect(i).collidepoint(pos):
                    self.team_drag_name = name
                    self.team_drag_from = 'available'
                    return

            for i,name in enumerate(self.team):
                if self.team_slot_rect(i).collidepoint(pos):
                    self.team_drag_name = name
                    self.team_drag_from = 'team'
                    return

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.team_drag_name is None:
                return

            pos = event.pos
            changed = False

            if self.team_drag_from == 'available':
                if self.team_panel().collidepoint(pos):
                    if (pos[0] >= self.team_panel().left + 550 and self.team_drag_name not in self.team and len(self.team) < 6):
                        self.team.append(self.team_drag_name)
                        changed = True

            elif self.team_drag_from == 'team':
                if pos[0] < self.team_panel().left + 540:
                    self.team.remove(self.team_drag_name)
                    changed = True

            self.team_drag_name = None
            self.team_drag_from = None

            if changed:
                self.on_select('team', self.team)

    def draw_box(self, rect, color = COLORS['white']):
        pygame.draw.rect(self.display_surface, color, rect, 0, 4)
        pygame.draw.rect(self.display_surface, COLORS['gray'], rect, 4, 4)

    def draw_floors(self):
        floor = self.bg_surfs['floor']
        for sprite in self.sprites:
            if isinstance(sprite, MenuMonster):
                floor_rect = floor.get_frect(center = sprite.base_pos + pygame.Vector2(0, sprite.rect.height / 2 - 10))
                self.display_surface.blit(floor, floor_rect)

    def draw_buttons(self):
        title = self.title_font.render('Creature Battle', True, COLORS['black'])
        self.display_surface.blit(title, title.get_frect(center = (WINDOW_WIDTH / 2, 130)))

        for i, text in enumerate(self.buttons):
            rect = self.button_rect(i)
            selected = i == self.index
            self.draw_box(rect)
            
            color = COLORS['black'] if selected else COLORS['gray']
            text_surf = self.font.render(text, True, color)
            self.display_surface.blit(text_surf, text_surf.get_frect(center = rect.center))

    def draw_text(self, text, center, font = None, color = COLORS['black']):
        surf = (font or self.font).render(text, True, color)
        self.display_surface.blit(surf, surf.get_frect(center = center))

    def draw_levels(self):
        panel = self.levels_panel()
        self.draw_box(panel)
        self.draw_text('Levels', (panel.centerx, panel.top + 45))

        for i in range(LEVEL_COUNT):
            rect = self.level_rect(i)
            unlocked = i < self.save_data['unlocked_level']
            completed = (i + 1) in self.save_data['completed_levels']

            if self.difficulty == 'hard':
                color = pygame.Color('#e64b4b') if unlocked else pygame.Color('#8b3030')
            else:
                color = COLORS['white'] if unlocked else COLORS['gray']
            self.draw_box(rect, color)

            if completed:
                pygame.draw.rect(self.display_surface, pygame.Color('green'), rect.inflate(-10,-10),4,4)

            if i == self.level_index:
                pygame.draw.rect(self.display_surface, COLORS['red'], rect.inflate(-18,-18),3,4)
            self.draw_text(str(i+1), (rect.centerx, rect.centery - 10), color=COLORS['black'])
            if not unlocked:
                self.draw_text('', (rect.centerx, rect.centery + 25), self.small_font, COLORS['black'])

            elif completed:
                self.draw_text('', (rect.centerx, rect.centery + 25), self.small_font, pygame.Color('green'))

        self.draw_text('ESC - back', (WINDOW_WIDTH / 2 + 100, WINDOW_HEIGHT / 2 + 200), self.small_font, COLORS['gray'])
        self.draw_text('<> - to move', (WINDOW_WIDTH / 2 - 100, WINDOW_HEIGHT / 2 + 200), self.small_font, COLORS['gray'])

        endless_rect = self.endless_rect()
        self.draw_box(endless_rect)

        if endless_rect.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(self.display_surface, COLORS['red'], endless_rect.inflate(-10,-10), 3, 4)

        
        self.draw_text('ENDLESS MODE', endless_rect.center)
        easy_rect = self.easy_rect()
        hard_rect = self.hard_rect()

        easy_color = pygame.Color('#287b45')
        hard_color = pygame.Color('#a52b2b')

        self.draw_box(easy_rect, easy_color)
        self.draw_box(hard_rect, hard_color)

        if self.difficulty == 'easy':
            pygame.draw.rect(self.display_surface, COLORS['black'], easy_rect.inflate(-6,-6),4,4)
        else:
            pygame.draw.rect(self.display_surface, COLORS['black'], hard_rect.inflate(-6,-6),4,4)

        self.draw_text('EASY MODE', easy_rect.center, self.small_font, color=COLORS['white'])
        self.draw_text('HARD MODE', hard_rect.center, self.small_font,color=COLORS['white'])

        if easy_rect.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(self.display_surface, COLORS['red'], easy_rect.inflate(-10,-10), 3, 4)

        if hard_rect.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(self.display_surface, COLORS['red'], hard_rect.inflate(-10,-10), 3, 4)

    def draw_team(self):
        panel = self.team_panel()
        self.draw_box(panel)

        self.draw_text('YOUR TEAM', (panel.centerx, panel.top + 40))
        self.draw_text('AVAILABLE MONSTERS', (panel.left + 265, panel.top + 80), self.small_font)
        self.draw_text(f'TEAM {len(self.team)}/6', (panel.left + 830, panel.top + 80), self.small_font)

        for i, name in enumerate(self.bestiary_names):
            rect = self.team_available_rect(i)
            selected = rect.collidepoint(pygame.mouse.get_pos()) or name == self.team_drag_name

            self.draw_box(rect)

            if selected:
                pygame.draw.rect(self.display_surface, COLORS['red'], rect.inflate(-6,-6),3,4)

            image = self.simple_surfs[name]
            image_rect = image.get_frect(center=(rect.centerx, rect.centery - 10))
            self.display_surface.blit(image, image_rect)

            self.draw_text(name, (rect.centerx, rect.bottom - 12), self.small_font)

        for i in range(6):
            rect = self.team_slot_rect(i)
            hovered = rect.collidepoint(pygame.mouse.get_pos())
            if hovered:
                pygame.draw.rect(self.display_surface, COLORS['red'], rect.inflate(-6,-6),3,4)
            self.draw_box(rect)

            if i < len(self.team):
                name = self.team[i]
                image = self.simple_surfs[name]
                image_rect = image.get_frect(center=(rect.left + 65, rect.centery))
                self.display_surface.blit(image, image_rect)

                self.draw_text(name, (rect.left + 165, rect.centery), self.small_font)

            else:
                self.draw_text('Empty slot', rect.center, self.small_font, COLORS['gray'])

        if self.team_drag_name:
            image = self.simple_surfs[self.team_drag_name]
            image_rect = image.get_frect(center=pygame.mouse.get_pos())
            self.display_surface.blit(image, image_rect)

        self.draw_text('Drag monsters to add or remove them', (panel.centerx, panel.bottom - 40), self.small_font, COLORS['gray'])
        self.draw_text('ESC - back', (panel.centerx, panel.bottom - 15), self.small_font, COLORS['gray'])


    def draw_settings(self):
        rect = pygame.FRect(0, 0, 560, 300)
        rect.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        self.draw_box(rect)
        self.draw_text('Settings', (rect.centerx, rect.top + 60))
        self.draw_text(f'Music volume:  < {int(self.volume * 100)}% >', (rect.centerx, rect.top + 160))
        self.draw_text('ESC - back', (rect.centerx, rect.bottom - 25), self.small_font, COLORS['gray'])

    def draw_bestiary(self):
        panel = self.bestiary_panel()
        self.draw_box(panel)

        self.draw_text('BESTIARY', (panel.centerx, panel.top + 45))

        for i, name in enumerate(self.bestiary_names):
            rect = self.bestiary_rect(i)
            selected = i == self.bestiary_index

            self.draw_box(rect, COLORS['white'])

            if selected:
                pygame.draw.rect(self.display_surface, COLORS['red'], rect.inflate(-6,-6),4,4)

            image = self.simple_surfs[name]
            image_rect = image.get_frect(center=(rect.centerx, rect.centery - 10))

            self.display_surface.blit(image, image_rect)
            self.draw_text(name, (rect.centerx, rect.bottom - 12), self.small_font)

        if not self.bestiary_names:
            self.draw_text('No monsters found', (panel.centerx, panel.centery))
            return
        name = self.bestiary_names[self.bestiary_index]
        data = MONSTER_DATA[name]

        info_rect = pygame.FRect(panel.left + 570, panel.top + 90, 510, 430)

        self.draw_box(info_rect)
        self.draw_text(name, (info_rect.centerx, info_rect.top + 40))

        surf = self.front_surfs.get(name, self.back_surfs.get(name))
        image_rect = surf.get_frect(center=(info_rect.centerx, info_rect.top + 150))

        self.display_surface.blit(surf, image_rect)

        self.draw_text(f"Element: {data['element'].upper()}", (info_rect.centerx, info_rect.top + 265), self.small_font)

        self.draw_text(f"Max health: {data['health']}", (info_rect.centerx, info_rect.top + 290), self.small_font)
        self.draw_text('Possible abilities:', (info_rect.centerx, info_rect.top + 320), self.small_font)

        abilities = list(ABILITIES_DATA.items())

        for i, (ability, ability_data) in enumerate(abilities):
            col = i %2
            row = i // 2
            x = info_rect.left + 130 + col * 250
            y = info_rect.top + 350 + row * 28

            self.draw_text(f"{ability}: {ability_data['damage']} DMG", (x,y), pygame.font.Font(None, 22))

        self.draw_text('ESC - back', (panel.centerx, panel.bottom - 12), self.small_font, COLORS['gray'])

    def draw_score(self):
        rect = pygame.FRect(0,0,680,500)
        rect.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        self.draw_box(rect)
        self.draw_text('PLAYER SCORE', (rect.centerx, rect.top + 45))

        unlocked = min(self.save_data['unlocked_level'], LEVEL_COUNT)

        stats = [
            ('Unlocked levels', f'{unlocked} / {LEVEL_COUNT}'),
            ('Enemies killed', self.save_data['total_kills']),
            ('Endless kills', self.save_data['endless_kills_total']),
            ('Victories', self.save_data['total_wins']),
            ('Defeats', self.save_data['total_losses']),
            ('Monster deaths', self.save_data['monster_deaths']),
            ('Battles played', self.save_data['battles_played']),
            ('Best endless score', self.save_data['best_endless'])
        ]

        for i, (name, value) in enumerate(stats):
            y = rect.top + 110 + i * 43

            self.draw_text(name, (rect.centerx - 130, y), self.small_font)
            self.draw_text(str(value), (rect.centerx + 190, y), self.small_font)

        self.draw_text('ESC - back', (rect.centerx, rect.bottom - 25), self.small_font, COLORS['gray'])

    def update(self, dt):
        self.sprites.update(dt)
        self.buttons_visible = True
        self.menu_time += dt
        self.input()

    def draw(self):
        self.display_surface.blit(self.bg_surfs['bg'], (0, 0))
        self.draw_floors()
        self.sprites.draw(self.display_surface)
        if self.buttons_visible:
            match self.page:
                case 'main': self.draw_buttons()
                case 'team': self.draw_team()
                case 'levels': self.draw_levels()
                case 'settings': self.draw_settings()
                case 'bestiary': self.draw_bestiary()
                case 'score': self.draw_score()
