from flask import Flask, render_template, request
from calculator import airports, distance_nm, flight_time, fuel_consumption, format_time, get_metar
import math

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/plan", methods=["POST"])
def plan():
    departure = request.form["departure"]
    arrival = request.form["arrival"]
    cruise_speed = float(request.form["cruise_speed"])
    fuel_burn = float(request.form["fuel_burn"])
    dep = airports[departure.lower()]
    arr = airports[arrival.lower()]

    tot_dist = distance_nm(dep, arr)
    t_flight_time = flight_time(tot_dist, cruise_speed)
    t_fuel_consumption = fuel_consumption(t_flight_time, fuel_burn)
    
    return(f"{dep['name']} -> {arr['name']}: {tot_dist:.2f}, {format_time(t_flight_time)}, {math.ceil(t_fuel_consumption)}L")

        

if __name__ == "__main__":
    app.run(debug=True)