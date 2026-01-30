import csv
from datetime import datetime, timedelta
import random
import numpy as np
import colorednoise as cn
from stations import stations

def time_coeff(hour):
  if hour < 6:
    return 0.4
  elif hour < 9:
    return 1.3
  elif hour < 12:
    return 1.0
  elif hour < 16:
    return 0.8
  elif hour < 20:
    return 1.5
  else:
    return 0.9
  
def day_coeff(dt):
  # weekend effect
  return 0.7 if dt.weekday() >= 5 else 1.0

def surge_coeff():
  # 5% chance of demand spikes
  if random.random() < 0.05:
    return random.uniform(1.8, 2.5)
  return 1.0

def generate_noise(total_steps, base_demand):
  beta = 1.5 # mildly correlated
  noise = cn.powerlaw_psd_gaussian(beta, total_steps)
  noise = noise / np.std(noise) # normalization  
  return noise * (base_demand * 0.2)

def noise(base):
  return random.gauss(0, base * 0.2)

def generate_demand(base, dt, step, noise):
  demand = (
    base *
    time_coeff(dt.hour) *
    day_coeff(dt) *
    surge_coeff() +
    noise[step]
  )

  return max(0, int(round(demand)))



def generate_gaussian_demand(base, dt):
  demand = (
    base *
    time_coeff(dt.hour) *
    day_coeff(dt) *
    surge_coeff() + 
    noise(base)
  )

  return max(0, round(demand))



random.seed(42)
np.random.seed(42)

DAYS = 360
BUCKET_MINUTES = 10

buckets_per_day = 24 * (60 // BUCKET_MINUTES)
total_steps = DAYS * buckets_per_day

start_time = datetime(2025, 1, 1, 0, 0)
bucket_delta = timedelta(minutes=BUCKET_MINUTES)

station_noise = {
  st["id"]: generate_noise(total_steps, st["base_demand"]) for st in stations
}

with open("demand_log.csv", "w", newline="") as f:
  writer = csv.writer(f)
  writer.writerow([
    "timestamp",
    "station_id",
    "city",
    "area",
    "lat",
    "lon",
    "swaps_count"
  ]) 

  current_time = start_time
  step = 0

  for _ in range(total_steps):
    for st in stations:
      swaps = generate_gaussian_demand(
        st["base_demand"],
        current_time,
        # step,
        # station_noise[st["id"]]
      )

      writer.writerow([
        current_time.isoformat(),
        st["id"],
        st["city"],
        st["area"],
        st["lat"],
        st["lon"],
        swaps
      ])
    
    current_time += bucket_delta
    step += 1