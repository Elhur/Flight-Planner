import math
import csv
import requests

def get_metar(icao):
    try: 
        response = requests.get("https://aviationweather.gov/api/data/metar", params={"ids": icao, "format": "json"}, timeout=10)
    except requests.exceptions.RequestException:
        return "A problem occurred. Try reloading."
    if response.status_code == 204:
        return "METAR unavailable"
    else:
        data = response.json()
        metar_dct = data[0]
        return metar_dct["rawOb"]

def load_airports(path):
    airports = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            airports[row["ident"].lower()] =  (
                {'name': row["name"], 'latitude': float(row["latitude_deg"]), 'longitude': float(row["longitude_deg"]), 'icao':row['ident']})

            if len(row["iata_code"]) != 0:
                airports[row["iata_code"].lower()] = airports[row["ident"].lower()]
    return airports

airports = load_airports("airports.csv")

def get_airport(point):
    code = input(f"{point} airport code: ")
    while code.lower() not in airports: 
        print('Airport code not found, try again')
        code = input(f"{point} airport code: ")
    else:
        print(f"Airport {airports[code.lower()]["name"]} selected")
        return airports[code.lower()]

def nearest_airport(lat, lon):
    click = {'latitude': float(lat), 'longitude': float(lon)}
    click_distance = {}
    for code, info in airports.items():
        click_distance[code] = distance_nm(click, info)

    return min(click_distance, key=click_distance.get)

def route_distance(route):
    total = 0
    leg_distance = {}
    for i in range(len(route) - 1):
        leg_distance[i+1] = distance_nm(route[i], route[i+1])
        total += distance_nm(route[i], route[i+1])
    return leg_distance, total

 
def distance_nm(dep, arr):
    latd = math.radians(dep['latitude'])
    longd = math.radians(dep['longitude'])
    lata = math.radians(arr['latitude'])
    longa = math.radians(arr['longitude'])
    R = 3440.065

    a = (math.sin((lata - latd)/2)) ** 2 + math.cos(latd) * math.cos(lata) * (math.sin((longa-longd) / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = R * c
    return distance

def ask_positive_number(prompt):
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("It must be a number. Try again.")
            continue
        if value <= 0:
            print('It must be a number bigger than 0. Try again.')
            continue
        return value
    
def flight_time(distance, speed):
    flight_time = distance / speed
    return flight_time

def format_time(t_flight_time):
    rounded_time = math.ceil(t_flight_time * 60)/60
    t = f"{(rounded_time // 1):.0f}:{round((rounded_time % 1) * 60):02d}"
    return t
    
def fuel_consumption(flight_time, burn):
    fuel_consumption = burn * (flight_time + 0.5)
    return fuel_consumption

def main():
    dep = get_airport('Departure')
    arr = get_airport('Arrival')
    tot_dist = distance_nm(dep, arr)
    speed = ask_positive_number("Aircraft's cruise speed: ")
    burn = ask_positive_number("Aircraft's consumption rate: ")
    t_flight_time = flight_time(tot_dist, speed)
    t_fuel_consumption = fuel_consumption(t_flight_time, burn)

    print(f"{dep['name']} -> {arr['name']}: {tot_dist:.2f}, {format_time(t_flight_time)}, {math.ceil(t_fuel_consumption)}L")
    print(get_metar(dep['icao']))
    print(get_metar(arr['icao']))
    
if __name__ == "__main__":
    main()