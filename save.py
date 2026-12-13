import json
from os.path import exists

SAVE_FILE = 'save.json'

DEFAULT_SAVE = {
    'difficulty':'easy',

    'unlocked_level':1,
    'completed_levels':[],
    
    'easy_unlocked_level':1,
    'easy_completed_levels':[],

    'hard_unlocked_level':1,
    'hard_completed_levels':[],

    'best_endless':0,
    'music_volume':0.5,

    'total_kills':0,
    'endless_kills_total':0,
    'total_losses':0,
    'total_wins':0,
    'monster_deaths':0,
    'battles_played':0,
    'monster_kills': {},

    'unlocked_monsters': [
    'Jacana',
    'Larvea',
    'Pouch',
    'Sparchu',
    'Plumette',
    'Finsta',
    'Draem',
    'Atrox',
    'Friolera'
    ],

    'player_monsters':[
        'Plumette',
        'Sparchu',
        'Finsta',
        'Larvea',
        'Jacana',
        'Pouch',
        'Atrox',
        'Draem',
    ]
    
}

def load_save():
    if exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r') as file:
                data = json.load(file)
                if 'easy_unlocked_level' not in data:
                    data['easy_unlocked_level'] = data.get('unlocked_level', 1)

                if 'easy_completed_levels' not in data:
                    data['easy_completed_levels'] = data.get('completed_levels', []).copy()

                if 'hard_unlocked_level' not in data:
                    data['hard_unlocked_level'] = 1

                if 'hard_completed_levels' not in data:
                    data['hard_completed_levels'] = []

                if 'difficulty' not in data:
                    data['difficulty'] = 'easy'

            for key, value in DEFAULT_SAVE.items():
                if key not in data:
                    data[key] = value.copy() if isinstance(value, (dict, list)) else value

            for monster in DEFAULT_SAVE['unlocked_monsters']:
                if monster not in data['unlocked_monsters']:
                    data['unlocked_monsters'].append(monster)

            return data

        except (json.JSONDecodeError, OSError):
            pass

    return json.loads(json.dumps(DEFAULT_SAVE))

def save_game(data):
    with open(SAVE_FILE, 'w') as file:
        json.dump(data, file, indent=4)




