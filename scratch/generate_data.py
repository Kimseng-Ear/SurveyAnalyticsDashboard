import pandas as pd
import random
from datetime import datetime, timedelta

provinces = ["Phnom Penh", "Kandal", "Siem Reap", "Battambang", "Kampot", "Banteay Meanchey", "Takeo", "Kep", "Kampong Cham", "Preah Sihanouk"]
age_groups = ["18-24", "25-34", "35-44", "45-54", "55+"]
devices = ["mobile", "desktop", "tablet"]
recommendations = ["yes", "no"]
comments = [
    "Great service!", "A bit slow but okay", "Too expensive", "Very helpful staff",
    "Loved the experience", "Could be better", "Excellent quality", "Not satisfied",
    "Highly recommended", "The app crashed once", "Clean interface", "Responsive design",
    "Wait time was long", "Will use again", "Amazing!", "Good value for money"
]

data = []
start_id = 1022
start_date = datetime(2026, 1, 15, 8, 0)

for i in range(150):
    rid = start_id + i
    # Mix up date formats slightly
    dt = start_date + timedelta(hours=random.randint(0, 200), minutes=random.randint(0, 59))
    if i % 10 == 0:
        date_str = dt.strftime("%Y/%m/%d %H:%M")
    elif i % 15 == 0:
        date_str = "" # Missing date
    else:
        date_str = dt.strftime("%Y-%m-%d %H:%M")
    
    prov = random.choice(provinces)
    if i % 12 == 0:
        prov = prov.upper() # Inconsistent casing
    elif i % 20 == 0:
        prov = " " + prov + " " # Padding
    
    age = random.choice(age_groups)
    
    # Generate scores with some bias
    if prov == "Phnom Penh":
        score = random.choices([4, 5], weights=[0.4, 0.6])[0]
    elif prov == "Siem Reap":
        score = random.choices([1, 2, 3], weights=[0.3, 0.5, 0.2])[0]
    else:
        score = random.randint(1, 5)
        
    # Occasionally use text scores
    if i % 25 == 0:
        score = "five"
    
    dev = random.choice(devices)
    rec = random.choice(recommendations)
    comm = random.choice(comments) if i % 3 == 0 else ""
    
    data.append([rid, date_str, prov, age, score, dev, rec, comm])

df_new = pd.DataFrame(data, columns=["response_id", "submit_time", "province", "age_group", "score", "device", "recommend", "comment"])

# Append to existing or rewrite? Let's rewrite to ensure a clean "intermediate" look with ~170 rows total
try:
    df_old = pd.read_csv("survey_responses.csv")
    df_total = pd.concat([df_old, df_new], ignore_index=True)
except:
    df_total = df_new

df_total.to_csv("survey_responses.csv", index=False)
print(f"Added {len(df_new)} rows. Total rows: {len(df_total)}")
