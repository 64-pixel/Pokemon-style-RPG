from settings import *
from support import *
from timer import Timer
from monster import *
from random import choice, random
import pygame
import json
from os.path import exists
from ui import UI, OpponentUI
from attack import AttackAnimationSprite, CriticalHitText, HealingEffect, PoisonEffect
from menu import MainMenu
from save import load_save, save_game
from evolution import EvolutionScreen


PLAYER_MONSTER_LIST = ['Sparchu', 'Plumette', 'Jacana', 'Finsta', 'Pouch', 'Larvea']

class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Creature Battle')
        self.clock = pygame.time.Clock()
        self.running = True
        self.import_assets()
        self.save_data = load_save()

        
        

        self.hud_font = pygame.font.Font(None, 32)
        self.big_font = pygame.font.Font(None, 80)
        self.timers = {}
        self.delayed = []

        self.endless = False

        self.open_menu()

    def open_menu(self, page = 'main'):
        self.state = 'menu'
        self.play_music('menu_music')
        self.menu = MainMenu(self.back_surfs, self.front_surfs, self.bg_surfs, self.attack_frames,
                             self.audio, self.menu_input, page, self.save_data, self.simple_surfs)

    def play_music(self, name):
        if name not in self.audio:
            name = 'music'
        for other in ('music', 'menu_music', 'evolution'):
            if other != name and other in self.audio:
                self.audio[other].stop()
        if self.audio[name].get_num_channels() == 0:
            self.audio[name].set_volume(self.save_data['music_volume'])
            self.audio[name].play(-1)

    def play_evolution_music(self):
        for name in ('music', 'menu_music', 'evolution'):
            if name in self.audio:
                self.audio[name].stop()

        self.audio['evolution'].set_volume(self.save_data['music_volume'])
        self.audio['evolution'].play()

    def menu_input(self, action, level = None):
        if action == 'play':
            self.start_battle(level)
        elif action == 'team':
            self.save_data['team'] = level
            save_game(self.save_data)
        elif action == 'difficulty':
            save_game(self.save_data)
        elif action == 'endless':
            self.start_battle(endless=True)
        elif action == 'volume':
            self.save_data['music_volume'] = level
            save_game(self.save_data)
        elif action == 'quit':
            self.running = False

    def start_battle(self, level=None, endless=False):
        self.state = 'battle'
        self.endless = endless
        self.save_data['battles_played'] += 1
        save_game(self.save_data)
        self.level = level
        self.endless_kills = 0
        self.play_music('music')
        self.endless_hp_bonus = 0

        if endless:
            self.health_mult = 1
            self.opponents_left = 0
            monster_count = 6

        else:
            data = get_level_data(level)
            self.health_mult = data['health_mult']

            if level in BOSS_LEVELS:
                self.opponents_left = 1
            else:
                self.opponents_left = data['opponents']

            if self.save_data['difficulty'] == 'easy':
                monster_count = 6
            else:
                monster_count = data['player_monsters']


        self.player_active = True

        self.all_sprites = pygame.sprite.Group()

        names = [name for name in self.save_data.get('team', []) if name in self.back_surfs][:monster_count]
        if not names:
            self.open_menu('team')
            return
        self.player_monsters = [Monster(name, self.back_surfs[name]) for name in names]
        for monster in self.player_monsters:
            monster.defeated_opponents = self.save_data['monster_kills'].get(monster.name, 0)
        self.last_player_attacker = None
        self.monster = self.player_monsters[0]
        self.all_sprites.add(self.monster)
        self.spawn_opponent()

        self.ui = UI(self.monster, self.player_monsters, self.simple_surfs, self.get_input)
        self.opponent_ui = OpponentUI(self.opponent, self.is_boss)

        self.delayed = []
        self.timers = {'player end': Timer(1000, func = self.opponent_turn),
                       'opponent end': Timer(1000, func = self.player_turn)}

    def check_evolution(self):
        self.pending_evolutions = []

        for monster_name in self.save_data['player_monsters']:
            next_evolution = EVOLUTIONS.get(monster_name)

            if not next_evolution:
                continue

            kills = self.save_data['monster_kills'].get(monster_name, 0)

            if kills >= EVOLUTION_KILLS_REQUIRED and next_evolution in self.back_surfs and next_evolution in self.front_surfs:
                self.pending_evolutions.append({
                    'old':monster_name,
                    'new':next_evolution
                })

    def start_evolution(self):
        if not self.pending_evolutions:
            self.open_menu()
            return
        evolution = self.pending_evolutions.pop(0)
        self.play_evolution_music()

        self.evolution_screen = EvolutionScreen(evolution['old'], evolution['new'], self.front_surfs, self.bg_surfs['bg'])
        self.state = 'evolution'


    def finish_evolution(self):
        evolution = self.evolution_screen

        old_name = evolution.old_name
        new_name = evolution.new_name

        if old_name in self.save_data['player_monsters']:
            index = self.save_data['player_monsters'].index(old_name)
            self.save_data['player_monsters'][index] = new_name

        self.save_data['monster_kills'][old_name] = 0
        self.save_data['monster_kills'][new_name] = 0

        if old_name not in self.save_data['unlocked_monsters']:
            self.save_data['unlocked_monsters'].append(old_name)

        if new_name not in self.save_data['unlocked_monsters']:
            self.save_data['unlocked_monsters'].append(new_name)

        save_game(self.save_data)

        if self.pending_evolutions:
            self.start_evolution()
        else:
            self.open_menu()

    def spawn_opponent(self):
        self.is_boss = False

        if self.endless:
            self.health_mult = 1 + (self.endless_kills // 3) * 0.15
            name = choice(list(MONSTER_DATA.keys()))

        else:
            self.opponents_left -= 1

            if self.level in BOSS_LEVELS and self.opponents_left == 0:
                name = BOSS_LEVELS[self.level]
                self.is_boss = True
            else:
                name = choice(list(MONSTER_DATA.keys()))

        opponent_health_mult = self.health_mult

        if self.is_boss:
            opponent_health_mult *= 3

        self.opponent = Opponent(name, self.front_surfs[name], self.all_sprites, opponent_health_mult)

        
    def opponent_defeated(self):
        self.save_data['total_kills'] += 1

        if self.last_player_attacker is not None:
            monster = self.last_player_attacker
            monster.defeated_opponents += 1
            self.save_data['monster_kills'][monster.name] = monster.defeated_opponents

        if self.endless:
            self.save_data['endless_kills_total'] += 1
        save_game(self.save_data)
        self.opponent.kill()

        if self.endless:
            self.endless_kills += 1
            if self.endless_kills % 5 == 0:
                for monster in self.player_monsters:
                    monster.max_health += 10
                    if monster.health >0:
                        monster.health += 10

            self.spawn_opponent()
            self.opponent_ui.monster = self.opponent
            self.opponent_ui.is_boss = self.is_boss
            self.player_active = True

        elif self.opponents_left > 0:
            self.spawn_opponent()
            self.opponent_ui.monster = self.opponent
            self.opponent_ui.is_boss = self.is_boss
            self.player_active = True

        else:
            self.finish_level(True)

    def finish_level(self, won):
        if self.state == 'result':
            return
        self.state = 'result'
        self.won = won
        if won:
            self.save_data['total_wins'] +=1
        else:
            self.save_data['total_losses'] +=1

        if self.endless:
            self.save_data['best_endless'] = max(self.save_data['best_endless'], self.endless_kills)
        elif won:
            if self.save_data['difficulty'] == 'easy':
                completed_key = 'easy_completed_levels'
                unlocked_key = 'easy_unlocked_level'
            else:
                completed_key = 'hard_completed_levels'
                unlocked_key = 'hard_unlocked_level'

            if self.level not in self.save_data[completed_key]:
                self.save_data[completed_key].append(self.level)

            self.save_data[unlocked_key] = max(self.save_data[unlocked_key], min(self.level + 1, LEVEL_COUNT))

            self.save_data['completed_levels'] = self.save_data[completed_key].copy()
            self.save_data['unlocked_level'] = self.save_data[unlocked_key]

        save_game(self.save_data)

        self.check_evolution()

        if won:
            self.opponent.kill()
            


    def delay(self, ms, func):
        timer = Timer(ms, func = func)
        timer.activate()
        self.delayed.append(timer)

    def get_input(self, state, data = None):
        if state == 'attack':
            self.apply_attack(self.monster, self.opponent, data)

        elif state == 'heal':
            self.monster.health += 50
            AttackAnimationSprite(self.monster, self.attack_frames['green'], self.all_sprites)
            self.audio['green'].play()

        elif state == 'special':
            if not self.monster.use_special_ability(self.opponent):

                return
            else:

                if self.monster.special_ability['effect'] == 'heal':
                    HealingEffect(self.monster, self.all_sprites)
                elif self.monster.special_ability['effect'] == 'poison':
                    PoisonEffect(self.opponent, self.all_sprites)
                

        elif state == 'switch':
            self.monster.kill()
            self.monster = data
            self.all_sprites.add(self.monster)
            self.ui.monster = self.monster

        elif state == 'escape':
            self.open_menu()
            return

        self.player_active = False
        self.timers['player end'].activate()

    def apply_attack(self, attacker, target, attack):
        attacker.lunge()
        self.delay(250, lambda: self.resolve_attack(attacker, target, attack))

    def resolve_attack(self, attacker, target, attack):
        if attacker in self.player_monsters:
            self.last_player_attacker = attacker
        attack_data = ABILITIES_DATA[attack]
        attack_multiplier = ELEMENT_DATA[attack_data['element']][target.element]
        damage = attack_data['damage'] * attack_multiplier
        if attacker.power_boost:
            damage *= attacker.special_ability['multiplier']
            attacker.power_boost = False
        if target.shield_active:
            damage *= (1 - target.special_ability['reduction'])
            target.shield_active = False
        is_critical = random() < CRITICAL_HIT_CHANCE
        if is_critical:
            damage *= CRITICAL_HIT_MULTIPLIER
            is_opponent = target is self.opponent
            CriticalHitText(target, self.all_sprites, is_opponent)
        target.health -= damage
        AttackAnimationSprite(target, self.attack_frames[attack_data['animation']], self.all_sprites)
        self.audio[attack_data['animation']].play()
        target.hit()

        if target.health > 0 and 'status' in attack_data:
            target.apply_status(attack_data['status'])

    def opponent_turn(self):
        if self.state != 'battle':
            return
        
        if self.opponent.health <= 0:
            self.opponent_defeated()
            return

        skip = self.opponent.process_status()

        if self.opponent.health <= 0:
                    self.opponent_defeated()
                    return

        if skip:
            self.timers['opponent end'].activate()
            return

        attack = choice(self.opponent.abilities)
        self.apply_attack(self.opponent, self.monster, attack)
        self.timers['opponent end'].activate()


    def player_turn(self):
        if self.state != 'battle':
            return
        for monster in self.player_monsters:
            if monster.special_cooldown > 0:
                monster.special_cooldown -=1
        skip = self.monster.process_status()

        if self.monster.health<= 0:
            self.save_data['monster_deaths'] += 1
            save_game(self.save_data)
            available_monsters = [monster for monster in self.player_monsters if monster.health > 0]

            if available_monsters:
                self.monster.kill()
                self.monster = available_monsters[0]
                self.all_sprites.add(self.monster)
                self.ui.monster = self.monster
                self.player_active = True
            else:
                self.finish_level(False)
            return
        if skip:
            self.timers['player end'].activate()
            return
        self.player_active = True
            
        

    def update_timers(self):
        for timer in self.timers.values():
            timer.update()
        for timer in self.delayed[:]:
            timer.update()
        self.delayed = [timer for timer in self.delayed if timer.active]


    def import_assets(self):
        self.back_surfs = folder_importer('images', 'back')
        self.front_surfs = folder_importer('images', 'front')
        self.bg_surfs = folder_importer('images', 'other')
        self.simple_surfs = folder_importer('images', 'simple')
        self.attack_frames = tile_importer(4, 'images', 'attacks')
        self.audio = audio_importer('audio')

    def draw_monster_floor(self):
        floor = self.bg_surfs['floor']
        for sprite in self.all_sprites:
            if isinstance(sprite, Creature):
                
                floor_rect = floor.get_frect(center = sprite.base_pos + pygame.Vector2(0, sprite.rect.height / 2 - 10))
                self.display_surface.blit(floor, floor_rect)

    def draw_scene(self):
        self.display_surface.blit(self.bg_surfs['bg'], (0,0))
        self.draw_monster_floor()
        for sprite in self.all_sprites:
            if isinstance(sprite, Creature):
                if sprite.get_shield_active():
                    shield = sprite.get_shield_image()
                    shield_rect = shield.get_rect(center=sprite.rect.center)
                    self.display_surface.blit(shield, shield_rect)
                self.display_surface.blit(sprite.get_special_image(), sprite.rect)
            else:
                self.display_surface.blit(sprite.image, sprite.rect)


    def draw_hud(self):
        alive = len([monster for monster in self.player_monsters if monster.health > 0])
        if self.endless:
            text = f"ENDLESS MODE         Defeated: {self.endless_kills}    Your monsters: {alive}/{len(self.player_monsters)}"

        else:
            text = f'Level {self.level}   Enemies left: {self.opponents_left + 1}   Your monsters: {alive}/{len(self.player_monsters)}'
            
        surf = self.hud_font.render(text, True, COLORS['black'])

        self.display_surface.blit(surf, (20, 20))


    def run_battle(self, dt):
        self.update_timers()
        self.all_sprites.update(dt)
        if self.player_active:
            self.ui.update()
        if self.state != 'battle':   
            return

        self.draw_scene()
        self.ui.draw()
        self.opponent_ui.draw()
        self.draw_hud()

    def run_result(self, dt):
        self.all_sprites.update(dt)
        self.draw_scene()

        if self.endless:
            title = f"ENDLESS MODE - {self.endless_kills} defeated"
            text = ""
        elif self.won:
            title = f'Level {self.level} cleared!'
            text = f"press ENTER for exit"
        else:
            title = 'Defeat'
            text = f"press ENTER for exit"
        title_surf = self.big_font.render(title, True, COLORS['black'])
        text_surf = self.big_font.render(text, False, COLORS['gray'])
        self.display_surface.blit(title_surf, title_surf.get_frect(center = (WINDOW_WIDTH/ 2, WINDOW_HEIGHT / 2)))
        self.display_surface.blit(text_surf, text_surf.get_frect(center=(WINDOW_WIDTH/2, WINDOW_HEIGHT/2 + 60)))

    def run(self):
        while self.running:
            dt = self.clock.tick() / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if self.state == 'menu':
                    self.menu.handle_event(event)

                if self.state == 'result' and event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.start_evolution()

                if self.state == 'evolution':
                    self.evolution_screen.handle_event(event)

                    if self.evolution_screen.finished:
                        self.finish_evolution()


            if self.state == 'menu':
                self.menu.update(dt)
                if self.state == 'menu':
                    self.menu.draw()

            elif self.state == 'battle':
                self.run_battle(dt)

            elif self.state == 'result':
                self.run_result(dt)

            elif self.state == 'evolution':
                self.evolution_screen.update(dt)
                self.evolution_screen.draw(self.display_surface)

            pygame.display.update()

        pygame.quit()

if __name__ == '__main__':
    game = Game()
    game.run()
