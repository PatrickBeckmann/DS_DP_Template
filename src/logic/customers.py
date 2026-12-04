"""Sample customer data for the Customer Data Product.

Generates a small, deterministic, synthetic customer table so the product
can be developed and tested without access to a real CRM.
Run as a script to write the sample file to local/sample_data/.
"""

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

SEGMENTS = ["consumer", "small_business", "enterprise"]
COUNTRIES = ["DE", "FR", "NL", "ES", "IT", "PL", "AT", "BE"]
CITIES = {
    "DE": ["Berlin", "Hamburg", "Munich"],
    "FR": ["Paris", "Lyon", "Lille"],
    "NL": ["Amsterdam", "Utrecht"],
    "ES": ["Madrid", "Valencia"],
    "IT": ["Milan", "Rome"],
    "PL": ["Warsaw", "Krakow"],
    "AT": ["Vienna", "Graz"],
    "BE": ["Brussels", "Antwerp"],
}
FIRST_NAMES = ["Anna", "Lukas", "Marie", "Jan", "Sofia", "Luca", "Emma", "Tomasz", "Lea", "Pablo"]
LAST_NAMES = ["Schmidt", "Dubois", "de Vries", "Garcia", "Rossi", "Nowak", "Bauer", "Martin"]
COLUMNS = [
    "customer_id", "first_name", "last_name", "email", "country_code", "city",
    "segment", "created_at", "is_active", "lifetime_value_eur",
]


def generate_customers(n_rows: int = 200, seed: int = 42) -> pd.DataFrame:
    """Return a synthetic customer table with ``n_rows`` rows."""
    random.seed(seed)
    start = datetime(2019, 1, 1)
    rows = []
    for i in range(n_rows):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        country = random.choice(COUNTRIES)
        segment = random.choices(SEGMENTS, weights=[0.7, 0.2, 0.1])[0]
        created = start + timedelta(days=random.randint(0, 2000), minutes=random.randint(0, 1439))
        rows.append(
            {
                "customer_id": f"CUST-{i + 1:06d}",
                "first_name": first,
                "last_name": last,
                "email": f"{first.lower()}.{last.lower().replace(' ', '')}{i + 1}@example.com",
                "country_code": country,
                "city": random.choice(CITIES[country]),
                "segment": segment,
                "created_at": created.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "is_active": random.random() > 0.1,
                "lifetime_value_eur": round(random.lognormvariate(6, 0.8), 2),
            }
        )
    return pd.DataFrame(rows, columns=COLUMNS)


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[2] / "local" / "sample_data" / "customers.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    generate_customers().to_csv(output, index=False)
    print(f"Wrote sample customers to {output}")
