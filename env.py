import gym
from gym import spaces
import numpy as np

class FleetEnv(gym.Env):
    def __init__(self, sim, num_zones):
        super(FleetEnv,self).__init__()
        self.sim=sim; self.num_zones=num_zones
        self.observation_space=spaces.Box(low=0,high=1,shape=(num_zones,),dtype=np.float32)
        self.action_space=spaces.Discrete(num_zones)

    def reset(self,seed=None,options=None):
        self.sim.time=self.sim.demand["Time"].min()
        self.sim.active_requests=[]; self.sim.served_requests=[]; self.sim.unserved_requests=[]
        obs=self._get_obs(); return obs, {}

    def _get_obs(self):
        zone_counts=self.sim.fleet["Current_Zone"].value_counts(normalize=True)
        obs=np.zeros(self.num_zones)
        for i,z in enumerate(self.sim.demand["Zone"].unique()):
            if z in zone_counts: obs[i]=zone_counts[z]
        return obs.astype(np.float32)

    def step(self,action):
        self.sim.step_forward(); obs=self._get_obs()
        reward=-np.mean(self.sim.wait_times) if self.sim.wait_times else 0
        terminated=self.sim.time>=self.sim.end_time; truncated=False; info={}
        return obs,reward,terminated,truncated,info
