import joblib
import pandas as pd

# load model + scaler
model = joblib.load("model.pkl")
scaler = joblib.load("scaler.pkl")

# Replace these two examples with your test inputs
normal_example = {
    "size": 1200,
    "url_length": 80,
    "url_special_chars": 6,
    "url_query_params": 3,
    "referrer_length": 50,
    "user_agent_length": 120
}

attack_example = {
    "size": 9999,
    "url_length": 1000,
    "url_special_chars": 50,
    "url_query_params": 50,
    "referrer_length": 1000,
    "user_agent_length": 1000
}

def predict_and_print(example, label):
    df = pd.DataFrame([example], columns=[
        "size","url_length","url_special_chars","url_query_params","referrer_length","user_agent_length"
    ])
    scaled = scaler.transform(df)
    pred = model.predict(scaled)[0]
    proba = None
    try:
        proba = model.predict_proba(scaled)[0]
    except Exception as e:
        proba = f"predict_proba not available: {e}"

    print(f"--- {label} ---")
    print("input:", example)
    print("prediction:", pred)
    print("predict_proba:", proba)
    print()

predict_and_print(normal_example, "NORMAL EXAMPLE")
predict_and_print(attack_example, "ATTACK EXAMPLE")
