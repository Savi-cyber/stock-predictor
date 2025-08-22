import pandas as pd
import numpy as np
import pickle
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

# 1️⃣ Load your stock dataset
df = pd.read_csv("stock.csv")  # change path if needed

# 2️⃣ Select features and target
X = df[['Open Price', 'High Price', 'Low Price', 'Volume Traded']]
y = df['Close Price']

# 3️⃣ Split dataset
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4️⃣ Train the model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

""" # 5️⃣ Save the trained model
with open("stock_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ Model saved as stock_model.pkl") """

# 6️⃣ Evaluate model
y_pred = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)
print(f"RMSE: {rmse:.2f}")
print(f"R² Score: {r2:.4f}")

""" # 7️⃣ Load the model later for prediction
with open("stock_model.pkl", "rb") as f:
    loaded_model = pickle.load(f)

# 8️⃣ Make a prediction using a DataFrame with proper column names
sample_input = pd.DataFrame([[210.5, 215.2, 208.1, 1000000]],
                            columns=['Open Price', 'High Price', 'Low Price', 'Volume Traded'])

predicted_close = loaded_model.predict(sample_input)[0]
print(f"Predicted Close Price: {predicted_close:.2f}")
 """