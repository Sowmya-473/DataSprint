import pandas as pd
from fleet.simulation import FleetSimulation
from fleet.monitoring import plot_kpis

fleet_df=pd.read_csv("data/Fleet_Availability_Dataset__with_EVs_and_Charging_Stations_.csv")
demand_df=pd.read_csv("data/Expanded_Simulated_Fleet_Demand_Dataset.csv",parse_dates=["Time"])

sim=FleetSimulation(fleet_df,demand_df,step_minutes=5,city="Chennai")
results=sim.run()
plot_kpis(results)
