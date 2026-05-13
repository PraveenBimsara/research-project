import joblib
import pandas as pd

model = joblib.load("model.pkl")

normal = pd.DataFrame([{
    "size": 1200,
    "url_length": 80,
    "url_special_chars": 6,
    "url_query_params": 3,
    "referrer_length": 50,
    "user_agent_length": 120
}])

attack = pd.DataFrame([{
    "size": 9999,
    "url_length": 1000,
    "url_special_chars": 50,
    "url_query_params": 50,
    "referrer_length": 1000,
    "user_agent_length": 1000
}])

print("NORMAL:", model.predict(normal), model.predict_proba(normal))
print("ATTACK:", model.predict(attack), model.predict_proba(attack))
