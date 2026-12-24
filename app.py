from flask import Flask, render_template, request, jsonify
from calculator import airports, distance_nm, flight_time, fuel_consumption, format_time, get_metar, nearest_airport, route_distance
import math
from database import init_db, save_flight, get_flight
import json

init_db()

app = Flask(__name__)

@app.route("/nearest")
def nearest():
    nearest_lat = request.args["lat"]
    nearest_lon = request.args["lon"]
    nearest_code = airports[nearest_airport(nearest_lat, nearest_lon)]
    return jsonify({"code": nearest_code['icao'],"name": nearest_code['name']})

@app.route("/history")
def history():
    return render_template("history.html", rows = get_flight(), format_time=format_time)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/plan", methods=["POST"])
def plan():
    departure = request.form["departure"]
    arrival = request.form["arrival"]
    cruise_speed = float(request.form["cruise_speed"])
    fuel_burn = float(request.form["fuel_burn"])
    if departure.lower() not in airports:
        return render_template("index.html", departure = departure, arrival = arrival, cruise_speed = request.form["cruise_speed"], fuel_burn = request.form["fuel_burn"], error=f"Departure airport code {departure} not found. Try again.")

    if arrival.lower() not in airports:
        return render_template("index.html", departure = departure, arrival = arrival, cruise_speed = request.form["cruise_speed"], fuel_burn = request.form["fuel_burn"], error=f"Arrival airport code {arrival} not found. Try again.")
    
    dep = airports[departure.lower()]
    arr = airports[arrival.lower()]

    waypoints = json.loads(request.form["waypoints"])
    route = []
    route.append(dep)
    for points in waypoints:
        route.append({'latitude':points[0], 'longitude':points[1]})
    route.append(arr)
    legs, tot_dist = route_distance(route)

    route_points = []
    for p in route:
        route_points.append([p['latitude'], p['longitude']])

    t_flight_time = flight_time(tot_dist, cruise_speed)
    t_fuel_consumption = fuel_consumption(t_flight_time, fuel_burn)

    result = {
        "route": f"{dep['name']} → {arr['name']}",
        "icao": f"{dep['icao']} → {arr['icao']}",
        "distance": f"{tot_dist:.1f}",
        "time": format_time(t_flight_time),
        "fuel": f"{math.ceil(t_fuel_consumption)} L",
        "metar_dep": get_metar(dep['icao']),
        "metar_arr": get_metar(arr['icao']),
        "dep_lat": dep['latitude'],
        "dep_lon": dep['longitude'],
        "arr_lat": arr['latitude'],
        "arr_lon": arr['longitude'],
        "dep_icao": dep['icao'],
        "arr_icao": arr['icao'],
        "route_points": route_points
    }

    save_flight(dep['icao'], arr['icao'], cruise_speed, fuel_burn, tot_dist, t_flight_time, t_fuel_consumption)

    return render_template("index.html", result=result, departure = departure, arrival = arrival, cruise_speed = request.form["cruise_speed"], fuel_burn = request.form["fuel_burn"])
    

if __name__ == "__main__":
    app.run(debug=True)