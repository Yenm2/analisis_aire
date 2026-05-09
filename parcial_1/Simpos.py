import requests
import multiprocessing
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
            return {
                'name': data.get('name'),
                'occupation': data.get('occupation'),
                'age': data.get('age'),
                'status': data.get('status')
            }
    except Exception as e:
        print(f'⚠ Error fetching Simpson {character_id}: {e}')
    return None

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
    print('Iniciando recolección de datos con Multiprocessing...\n')

    # Usamos un Pool para manejar los procesos de forma eficiente
    # Esto es mucho más limpio que crear procesos manualmente uno por uno
    with multiprocessing.Pool(processes=multiprocessing.cpu_count()) as pool:
        
        # Ejecutamos las peticiones en paralelo
        print("Obteniendo datos de Pokemon...")
        pokemon_results = pool.map(fetch_pokemon_data, range(1, 11))
        
        print("Obteniendo datos de los Simpsons...")
        simpsons_results = pool.map(fetch_simpson_data, range(1, 11))

    # Filtrar resultados nulos (errores de API)
    pokemon_data = [p for p in pokemon_results if p]
    simpsons_data = [s for s in simpsons_results if s]

    print('\nGuardando datos en CSV...\n')
    
    save_to_csv(pokemon_data, 'pokemon.csv')
    save_to_csv(simpsons_data, 'simpsons.csv')
    
    print(f'\n¡Completado! Pokemon: {len(pokemon_data)}, Simpsons: {len(simpsons_data)}')