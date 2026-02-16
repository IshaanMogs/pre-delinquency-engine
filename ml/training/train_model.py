import pandas as pd
import xgboost as xgb
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler
import joblib

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/synthetic_transactions.csv")
MODEL_OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "../artifacts/xgb_model.pkl")
SCALER_OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "../artifacts/scaler.pkl")


def load_data():
    return pd.read_csv(DATA_PATH)


def train():
    df = load_data()

    X = df.drop(columns=["customer_id", "default_next_30_days"])
    y = df["default_next_30_days"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        use_label_encoder=False,
        eval_metric="logloss"
    )

    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)
    y_proba = model.predict_proba(X_test_scaled)[:, 1]

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    print("ROC-AUC Score:", roc_auc_score(y_test, y_proba))

    # Save artifacts
    os.makedirs(os.path.dirname(MODEL_OUTPUT_PATH), exist_ok=True)
    joblib.dump(model, MODEL_OUTPUT_PATH)
    joblib.dump(scaler, SCALER_OUTPUT_PATH)

    print("\nModel and scaler saved successfully.")


if __name__ == "__main__":
    train()
