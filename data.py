import pandas as pd

# Load CSVs
providers = pd.read_csv("providers.csv")
receivers = pd.read_csv("receivers.csv")
food_listings = pd.read_csv("food_listings.csv")
claims = pd.read_csv("claims.csv")

# Clean column names (remove leading/trailing spaces)
providers.rename(columns=lambda x: x.strip(), inplace=True)
receivers.rename(columns=lambda x: x.strip(), inplace=True)
food_listings.rename(columns=lambda x: x.strip(), inplace=True)
claims.rename(columns=lambda x: x.strip(), inplace=True)
