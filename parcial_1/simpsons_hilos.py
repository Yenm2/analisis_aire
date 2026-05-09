import requests
import threading
import csv
from typing import List, Dict

def fetch_pokemon_data(pokemon_id: int) -> Dict:
    url = f'https://pokeapi.co/api/v2/pokemon/{pokemon_id}/'
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                'name': data.get('name'),
                'type': ', '.join([t['type']['name'] for t in data.get('types', [])]),
                'height': data.get('height'),
                'weight': data.get('weight')
            }
    except Exception as e:
        print(f'⚠ Error fetching Pokemon {pokemon_id}: {e}')
    return None

def fetch_simpson_data(character_id: int) -> Dict:
    url = f'https://thesimpsonsapi.com/api/characters/{character_id}'
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            character = data
            return {
                'name': character.get('name'),
                'occupation': character.get('occupation'),
                'age': character.get('age'),
                'status': character.get('status')
            }
    except Exception as e:
        print(f'⚠ Error fetching Simpson {character_id}: {e}')
    return None

def collect_pokemon(pokemon_list: List[Dict], lock: threading.Lock):
    def fetch_and_store(pokemon_id):
        data = fetch_pokemon_data(pokemon_id)
        if data:
            with lock:
                pokemon_list.append(data)
                print(f'✓ Pokemon obtenido: {data["name"]}')
   
    threads = []
    for i in range(1, 11):  # IDs 1-10
        t = threading.Thread(target=fetch_and_store, args=(i,))
        threads.append(t)
        t.start()
   
    for t in threads:
        t.join()

def collect_simpsons(simpsons_list: List[Dict], lock: threading.Lock):
    def fetch_and_store(character_id):
        data = fetch_simpson_data(character_id)
        if data:
            with lock:
                simpsons_list.append(data)
                print(f'✓ Simpson obtenido: {data["name"]}')
   
    threads = []
    for i in range(1, 11):  
        t = threading.Thread(target=fetch_and_store, args=(i,))
        threads.append(t)
        t.start()
   
    for t in threads:
        t.join()

def save_to_csv(data: List[Dict], filename: str):
    if not data:
        print(f'⚠ No hay datos para guardar en {filename}')
        return
   
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = data[0].keys()
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f'Archivo guardado: {filename}')

if __name__ == '__main__':
    pokemon_data = []
    simpsons_data = []
   
    pokemon_lock = threading.Lock()
    simpsons_lock = threading.Lock()
   
    print('Iniciando recolección de datos...\n')
   
    t1 = threading.Thread(target=collect_pokemon, args=(pokemon_data, pokemon_lock))
    t2 = threading.Thread(target=collect_simpsons, args=(simpsons_data, simpsons_lock))
   
    t1.start()
    t2.start()
   
    t1.join()
    t2.join()
   
    print('\nGuardando datos en CSV...\n')
   
    save_to_csv(pokemon_data, 'pokemon.csv')
    save_to_csv(simpsons_data, 'simpsons.csv')
   
    print(f'\n¡Completado! Pokemon: {len(pokemon_data)}, Simpsons: {len(simpsons_data)}')