import requests
import threading
import csv


POKEMON_URL = "https://pokeapi.co/api/v2/pokemon/"
SIMPSON_URL = "https://thesimpsonsapi.com/api/characters/"


def get_pokemons():
    pokemons = []

    for i in range(1, 11):
        response = requests.get(f"{POKEMON_URL}{i}")
        if response.status_code == 200:
            data = response.json()

            
            ability_name = data["abilities"][0]["ability"]["name"]

            pokemons.append({
                "id": data["id"],
                "name": data["name"],
                "base_experience": data["base_experience"],
                "ability": ability_name
            })

    save_to_csv(
        "pokemons.csv",
        ["id", "name", "base_experience", "ability"],
        pokemons
    )

    print("Pokémons guardados en pokemons.csv")


def get_simpsons():
    simpsons = []

    for i in range(1, 11):
        response = requests.get(f"{SIMPSON_URL}{i}")
        if response.status_code == 200:
            data = response.json()

            simpsons.append({
                "id": data["id"],
                "name": data["name"],
                "age": data["age"],
                "birthdate": data["birthdate"]
            })

    save_to_csv(
        "simpsons.csv",
        ["id", "name", "age", "birthdate"],
        simpsons
    )

    print("Simpsons guardados en simpsons.csv")


def save_to_csv(filename, headers, data):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)


if __name__ == '__main__':
    t1 = threading.Thread(target=get_pokemons)
    t2 = threading.Thread(target=get_simpsons)

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    print("Proceso finalizado")
