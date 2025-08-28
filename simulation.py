import pandas as pd
import numpy as np
from datetime import timedelta
from utils import get_eta, get_weather

class FleetSimulation:
    def __init__(self, fleet_df, demand_df, step_minutes=5, city="Chennai"):
        self.fleet = fleet_df.copy()
        self.demand = demand_df.copy()
        self.city = city
        self.step = timedelta(minutes=step_minutes)
        self.time = self.demand["Time"].min()
        self.end_time = self.demand["Time"].max()
        self.active_requests, self.served_requests, self.unserved_requests = [], [], []
        self.incidents = []

        # Fleet state columns
        for col, default in [("Status", "free"), ("Remaining_Trip", 0), ("Busy_Time", 0)]:
            if col not in self.fleet.columns:
                self.fleet[col] = default
        self.fleet["Remaining_Trip"] = self.fleet["Remaining_Trip"].astype(float)
        self.fleet["Energy_Level(%)"] = self.fleet["Energy_Level(%)"].astype(float)

        # Metrics
        self.wait_times, self.ev_trips, self.ice_trips = [], 0, 0

    def add_incident(self, zone, end_time, severity="closed"):
        self.incidents.append({"zone": zone, "end_time": end_time, "severity": severity})

    def step_forward(self):
        # Add new requests
        new_reqs = self.demand[self.demand["Time"] == self.time]
        for _, r in new_reqs.iterrows():
            req = r.to_dict()
            req["Request_Time"], req["Assigned_Time"] = self.time, None
            self.active_requests.append(req)

        # Free finished vehicles
        for i, row in self.fleet.iterrows():
            if row["Status"] in ["busy", "charging"]:
                self.fleet.at[i, "Remaining_Trip"] -= self.step.seconds/60
                self.fleet.at[i, "Busy_Time"] += self.step.seconds/60
                if self.fleet.at[i, "Remaining_Trip"] <= 0:
                    self.fleet.at[i, "Status"] = "free"
                    self.fleet.at[i, "Remaining_Trip"] = 0

        # Prioritize ambulance & hospital
        self.active_requests.sort(key=lambda r: 0 if r["Vehicle_Type"]=="Ambulance" or r["Zone"]=="Hospital" else 1)

        still_unserved = []
        weather = get_weather(self.city)

        for req in self.active_requests:
            # Incident check
            incident_active = next((inc for inc in self.incidents if req["Zone"]==inc["zone"] and self.time<=inc["end_time"]), None)
            if incident_active and incident_active["severity"]=="closed":
                still_unserved.append(req)
                continue

            candidates = self.fleet[(self.fleet["Vehicle_Type"]==req["Vehicle_Type"]) & (self.fleet["Status"]=="free")]
            if len(candidates)==0:
                still_unserved.append(req)
                continue

            chosen = candidates.sample(1).iloc[0]
            idx = chosen.name
            dist, eta = get_eta(self.fleet.at[idx,"Current_Zone"], req["Zone"])

            # Weather penalty
            if "rain" in weather or "storm" in weather: eta *= 1.3
            if incident_active and incident_active["severity"]=="restricted": eta *= 1.5

            # EV battery
            if self.fleet.at[idx,"Fuel_Type"]=="EV":
                self.fleet.at[idx,"Energy_Level(%)"] = max(0, self.fleet.at[idx,"Energy_Level(%)"] - dist*2)
                if self.fleet.at[idx,"Energy_Level(%)"] < 20:
                    self.fleet.at[idx,"Status"]="charging"; self.fleet.at[idx,"Remaining_Trip"]=20; continue

            # Assign
            self.fleet.at[idx,"Status"]="busy"; self.fleet.at[idx,"Remaining_Trip"]=float(eta)
            self.fleet.at[idx,"Current_Zone"]=req["Zone"]
            req["Assigned_Time"] = self.time + timedelta(minutes=eta)
            wait_time = (req["Assigned_Time"] - req["Request_Time"]).seconds/60
            self.wait_times.append(wait_time)
            self.served_requests.append(req)
            if chosen["Fuel_Type"]=="EV": self.ev_trips+=1
            else: self.ice_trips+=1

        self.active_requests, self.time = still_unserved, self.time+self.step

    def run(self):
        while self.time<=self.end_time:
            self.step_forward()
        avg_wait = np.mean(self.wait_times) if self.wait_times else 0
        p90_wait = np.percentile(self.wait_times,90) if self.wait_times else 0
        return {"served":len(self.served_requests),"unserved":len(self.active_requests),
                "avg_wait":avg_wait,"p90_wait":p90_wait,
                "ev_trips":self.ev_trips,"ice_trips":self.ice_trips}
