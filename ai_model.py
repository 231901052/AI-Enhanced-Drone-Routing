import pickle
import numpy as np
import random


# Load trained obstacle prediction model
with open("obstacle_model.pkl", "rb") as f:
    model = pickle.load(f)

terrain_map = {}
wind_map = {}
BATTERY_LIMIT = 150

def generate_random_penalties(rows, cols, num_zones=30):
    terrain_map.clear()
    wind_map.clear()
    for _ in range(num_zones):
        x, y = random.randint(0, cols - 1), random.randint(0, rows - 1)
        terrain_map[(x, y)] = random.choice([2, 3])
    for _ in range(num_zones):
        x, y = random.randint(0, cols - 1), random.randint(0, rows - 1)
        wind_map[(x, y)] = random.choice([2, 3])

# Predict obstacle at a given cell
def predict_obstacle(x, y):
    wind = np.random.randint(0, 10)
    terrain = np.random.randint(0, 5)
    features = np.array([[x, y, wind, terrain]])
    return model.predict(features)[0] == 1

# Path memory store
learned_paths = {}  # key: (start, goal), value: list of (x, y) tuples

# Store a successful path
def store_path(start, goal, path):
    if path:
        learned_paths[(start, goal)] = path

# Retrieve a learned path if A* fails
def retrieve_learned_path(start, goal):
    return learned_paths.get((start, goal), [])

