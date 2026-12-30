"""Générateur de trafic (bibliothèque standard uniquement).

python outils/trafic.py --n 3000
python outils/trafic.py --n 1500 --profil B
"""
import argparse
import collections
import json
import random
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://localhost:8000/classer")
p.add_argument("--n", type=int, default=3000)
p.add_argument("--profil", choices=["A", "B"], default="A")
a = p.parse_args()
HUMIDITE = {"A": 6.8, "B": 8.1}[a.profil]


def envoyer(_):
    lot = {
        "humidite": round(max(0, random.gauss(HUMIDITE, 0.6)), 2),
        "moisies": round(random.uniform(0, 4.2), 2),
        "ardoisees": round(random.uniform(0, 6), 2),
    }
    req = urllib.request.Request(
        a.url, json.dumps(lot).encode(), {"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError:
        return "injoignable"


with ThreadPoolExecutor(20) as ex:
    bilan = collections.Counter(ex.map(envoyer, range(a.n)))
print("Codes reçus par le client :", dict(bilan))
