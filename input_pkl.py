import pandas as pd
import pickle

# 1️⃣ Load the saved model
with open("stock_model.pkl", "rb") as f:
    loaded_model = pickle.load(f)

# 2️⃣ Ask user for input
open_price = float(input("Enter Open Price: "))
high_price = float(input("Enter High Price: "))
low_price = float(input("Enter Low Price: "))
volume = float(input("Enter Volume Traded: "))

# 3️⃣ Create DataFrame with proper column names
user_input = pd.DataFrame([[open_price, high_price, low_price, volume]],
                          columns=['Open Price', 'High Price', 'Low Price', 'Volume Traded'])

# 4️⃣ Make prediction
predicted_price = loaded_model.predict(user_input)[0]

# 5️⃣ Display result
print(f"Predicted Close Price: {predicted_price:.2f}")

