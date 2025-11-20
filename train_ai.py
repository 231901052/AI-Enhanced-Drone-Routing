from sklearn.ensemble import RandomForestClassifier
import pickle
import numpy as np

# Simulated training data: [x, y, wind, terrain] → obstacle (1=yes, 0=no)
X = np.random.randint(0, 30, (1000, 4))  # More samples for better training
y = np.random.choice([0, 1], 1000, p=[0.7, 0.3])  # 30% chance of obstacle

model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
model.fit(X, y)

with open("obstacle_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("New obstacle_model.pkl trained and saved.")
