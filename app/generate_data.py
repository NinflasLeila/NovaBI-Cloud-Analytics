"""Génère des données fictives : clients, ventes, stocks -> /data/raw/*.csv"""
import csv
import os
import random
from datetime import date, timedelta

random.seed(42)
OUT = "/data/raw"
os.makedirs(OUT, exist_ok=True)

N_CUSTOMERS = 500
N_SALES = 20000

FIRST = ["Youssef", "Fatima", "Omar", "Salma", "Mehdi", "Khadija", "Hamza", "Imane", "Anas", "Sara"]
LAST = ["Alaoui", "Benani", "Idrissi", "Tazi", "Fassi", "Berrada", "Chraibi", "Lahlou", "Amrani", "Saidi"]
CITIES = ["Casablanca", "Rabat", "Marrakech", "Fes", "Tanger", "Agadir"]
CATEGORIES = ["Electronique", "Vetements", "Maison", "Sport", "Livres"]
WAREHOUSES = ["Casablanca", "Rabat", "Marrakech"]

# ---------- clients ----------
customers = []
for cid in range(1, N_CUSTOMERS + 1):
    f, l = random.choice(FIRST), random.choice(LAST)
    email = f"{f}.{l}{cid}@example.com"
    if random.random() < 0.02:  # donnée "sale" : email en majuscules + espaces
        email = f"  {email.upper()} "
    city = random.choice(CITIES) if random.random() > 0.01 else ""  # ville parfois vide
    signup = date.today() - timedelta(days=random.randint(100, 1000))
    customers.append([cid, f, l, email, city, "Maroc", signup.isoformat()])

with open(f"{OUT}/customers.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["customer_id", "first_name", "last_name", "email", "city", "country", "signup_date"])
    w.writerows(customers)

# ---------- produits / stocks ----------
products = []
for pid in range(1, 51):
    cat = random.choice(CATEGORIES)
    products.append((pid, f"{cat} Produit {pid}", cat, round(random.uniform(20, 2000), 2)))

with open(f"{OUT}/stock.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["product_id", "product_name", "category", "unit_price", "warehouse", "quantity", "snapshot_date"])
    for pid, name, cat, price in products:
        for wh in WAREHOUSES:
            w.writerow([pid, name, cat, price, wh, random.randint(0, 500), date.today().isoformat()])

# ---------- ventes ----------
sales = []
for sid in range(1, N_SALES + 1):
    pid, _, _, price = random.choice(products)
    sale_date = date.today() - timedelta(days=random.randint(0, 90))
    sales.append([sid, sale_date.isoformat(), random.randint(1, N_CUSTOMERS), pid,
                  random.randint(1, 5), price])
sales += random.sample(sales, 200)  # donnée "sale" : doublons

with open(f"{OUT}/sales.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["sale_id", "sale_date", "customer_id", "product_id", "quantity", "unit_price"])
    w.writerows(sales)

print(f"OK : {len(customers)} clients, {len(products) * len(WAREHOUSES)} lignes de stock, {len(sales)} ventes")
