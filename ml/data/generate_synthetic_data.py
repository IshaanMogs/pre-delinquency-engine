import pandas as pd
import numpy as np
import os

np.random.seed(42)

NUM_CUSTOMERS = 8000

def generate_data(n=NUM_CUSTOMERS):
    data = pd.DataFrame()

    # Basic customer id
    data["customer_id"] = range(1, n + 1)

    # Salary shift (days late compared to normal cycle)
    data["salary_delay_days"] = np.random.normal(loc=2, scale=3, size=n)
    data["salary_delay_days"] = np.clip(data["salary_delay_days"], 0, 15)

    # Savings account balance change (percentage drop over last 2 weeks)
    data["savings_balance_drop_pct"] = np.random.normal(loc=5, scale=10, size=n)
    data["savings_balance_drop_pct"] = np.clip(data["savings_balance_drop_pct"], 0, 60)

    # Gambling / risky spend increase (%)
    data["gambling_spend_increase_pct"] = np.random.exponential(scale=5, size=n)
    data["gambling_spend_increase_pct"] = np.clip(data["gambling_spend_increase_pct"], 0, 50)

    # Utility payment delay (days)
    data["utility_payment_delay_days"] = np.random.normal(loc=1, scale=2, size=n)
    data["utility_payment_delay_days"] = np.clip(data["utility_payment_delay_days"], 0, 20)

    # ATM withdrawals increase (%)
    data["atm_withdrawal_increase_pct"] = np.random.normal(loc=3, scale=7, size=n)
    data["atm_withdrawal_increase_pct"] = np.clip(data["atm_withdrawal_increase_pct"], 0, 40)

    # Failed auto-debit attempts (count)
    data["failed_autodebit_count"] = np.random.poisson(lam=0.5, size=n)

    # Risk score logic (simple weighted risk formula for label creation)
# Deterministic risk score
    risk_score = (
        2.5 * data["salary_delay_days"] +
        3.0 * data["savings_balance_drop_pct"] +
        3.5 * data["gambling_spend_increase_pct"] +
        2.0 * data["utility_payment_delay_days"] +
        1.5 * data["atm_withdrawal_increase_pct"] +
        8.0 * data["failed_autodebit_count"]
    )

    # Normalize
    risk_score = (risk_score - risk_score.mean()) / risk_score.std()

    # Clear separation
    data["default_next_30_days"] = 0
    data.loc[risk_score > 1.0, "default_next_30_days"] = 1

    # Add 5% noise
    noise_indices = np.random.choice(
        data.index,
        size=int(0.05 * len(data)),
        replace=False
    )

    data.loc[noise_indices, "default_next_30_days"] = 1 - data.loc[noise_indices, "default_next_30_days"]

    return data



if __name__ == "__main__":
    df = generate_data()

    output_path = os.path.join(os.path.dirname(__file__), "synthetic_transactions.csv")
    df.to_csv(output_path, index=False)

    print(f"Dataset generated successfully at {output_path}")
    print(df.head())
