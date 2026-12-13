import pygame
from os.path import join 
from os import walk

WINDOW_WIDTH, WINDOW_HEIGHT = 1280,720 

COLORS = {
    'black': '#000000',
    'red': '#ee1a0f',
    'gray': 'gray',
    'white': '#ffffff',
}

MONSTER_DATA = {
    'Plumette':    {'element': 'plant', 'health': 90},
    'Ivieron':     {'element': 'plant', 'health': 140},
    'Pluma':       {'element': 'plant', 'health': 160},
    'Sparchu':     {'element': 'fire',  'health': 70},
    'Cindrill':    {'element': 'fire',  'health': 100},
    'Charmadillo': {'element': 'fire',  'health': 120},
    'Finsta':      {'element': 'water', 'health': 50},
    'Gulfin':      {'element': 'water', 'health': 80},
    'Finiette':    {'element': 'water', 'health': 100},
    'Atrox':       {'element': 'fire',  'health': 50},
    'Pouch':       {'element': 'plant', 'health': 80},
    'Draem':       {'element': 'plant', 'health': 110},
    'Larvea':      {'element': 'plant', 'health': 40},
    'Cleaf':       {'element': 'plant', 'health': 90},
    'Jacana':      {'element': 'fire',  'health': 60},
    'Friolera':    {'element': 'water', 'health': 70},

}

ABILITIES_DATA = {
    'scratch': {'damage': 20,  'element': 'normal', 'animation': 'scratch', 'status':'stun'},
    'spark':   {'damage': 35,  'element': 'fire',   'animation': 'fire', 'status':'burn'},
    'nuke':    {'damage': 50,  'element': 'fire',   'animation': 'explosion', 'status':'burn'},
    'splash':  {'damage': 30,  'element': 'water',  'animation': 'splash', 'status':'sleep'},
    'shards':  {'damage': 50,  'element': 'water',  'animation': 'ice', 'status':'freeze'},
    'spiral':  {'damage': 40,  'element': 'plant',  'animation': 'green', 'status':'poison'}
}

STATUS_EFFECTS = {
    'poison': {'damage': 10, 'duration':3, 'skip':False},
    'burn': {'damage': 15, 'duration':2, 'skip':False},
    'stun': {'damage': 0, 'duration':1, 'skip':True},
    'freeze': {'damage': 0, 'duration':1, 'skip':True},
    'sleep': {'damage': 0, 'duration':2, 'skip':True}
}

ELEMENT_DATA = {
    'fire':   {'water': 0.5, 'plant': 2,   'fire': 1,   'normal': 1},
    'water':  {'water': 1,   'plant': 0.5, 'fire': 2,   'normal': 1},
    'plant':  {'water': 2,   'plant': 1,   'fire': 0.5, 'normal': 1},
    'normal': {'water': 1,   'plant': 1,   'fire': 1,   'normal': 1},
}


LEVEL_COUNT = 10

def get_level_data(level):
    return {
        'player_monsters': max(3, 6 - (level - 1) // 2),   
        'opponents': min(10, 1 + level),                   
        'health_mult': round(1 + 0.1 * (level - 1), 2),  
    }

EVOLUTIONS = {
    'Plumette': 'Ivieron',
    'Ivieron': 'Pluma',

    'Sparchu': 'Cindrill',
    'Cindrill': 'Charmadillo',

    'Finsta': 'Gulfin',
    'Gulfin': 'Finiette',

    'Larvea': 'Cleaf'

}

BOSS_LEVELS = {
    5:'Pluma',
    10:'Charmadillo'
}

EVOLUTION_KILLS_REQUIRED = 5

CRITICAL_HIT_CHANCE = 0.10
CRITICAL_HIT_MULTIPLIER = 2

SPECIAL_ABILITIES = {
    'Charmadillo':{
        'name':'Rage',
        'effect':'power',
        'multiplier':2,
        'cooldown':3
    },

    'Pluma':{
        'name':'Nature Shield',
        'effect':'shield',
        'reduction':0.5,
        'cooldown':3
    },
    'Finiette':{
        'name':'Healing Wave',
        'effect':'heal',
        'amount':100,
        'cooldown':3
    },
    'Cleaf':{
        'name':'Poison Touch',
        'effect':'poison',
        'cooldown':3
    }

}