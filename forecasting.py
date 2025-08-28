import numpy as np

class DemandForecaster:
    def __init__(self, demand_logs):
        self.demand_logs = demand_logs.copy()
        self.demand_logs["Hour"]=self.demand_logs["Time"].dt.hour
        self.demand_logs["Day"]=self.demand_logs["Time"].dt.dayofweek

    def forecast(self, zone, horizon_hours=1, weather=None, mode="balanced"):
        now=self.demand_logs["Time"].max(); future_time=now+pd.Timedelta(hours=horizon_hours)
        future_hour,future_day=future_time.hour,future_time.dayofweek
        zone_data=self.demand_logs[(self.demand_logs["Zone"]==zone)&(self.demand_logs["Hour"]==future_hour)&(self.demand_logs["Day"]==future_day)]
        if len(zone_data)==0: return {"P50":0,"P90":0}
        demand_counts=zone_data.groupby("Time").size()
        p50,p90=np.percentile(demand_counts,50),np.percentile(demand_counts,90)
        if weather:
            if "rain" in weather or "storm" in weather: p50*=1.3; p90*=1.5
        if mode=="safe": p50*=0.8; p90*=1.2
        elif mode=="aggressive": p50*=1.2; p90*=0.9
        return {"Zone":zone,"Horizon(hrs)":horizon_hours,"P50":round(p50,2),"P90":round(p90,2),"Mode":mode,"Weather":weather}
