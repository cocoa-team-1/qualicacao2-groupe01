"""QualiCacao, version instrumentée pour le TP2 (règles métier : voir TP1)."""
import itertools
import os
import random
import time

from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram, make_asgi_app
from pydantic import BaseModel, Field

APP_VERSION = os.getenv("APP_VERSION", "dev")
SIMULER_PANNE = os.getenv("SIMULER_PANNE", "0") == "1"  # /health répond 503
ERREUR_SUR = int(os.getenv("ERREUR_SUR", "0"))  # une erreur 500 toutes les N requêtes

app = FastAPI(title="QualiCacao", version=APP_VERSION)
REQUETES = Counter("qualicacao_requetes_total", "Requêtes /classer traitées", ["code"])
LOTS = Counter("qualicacao_lots_total", "Lots classés", ["grade"])
DUREE = Histogram("qualicacao_duree_seconds", "Durée de /classer", buckets=(0.05, 0.1, 0.25, 0.5, 1))
for code in ("200", "500"):
    REQUETES.labels(code=code)  # séries créées à 0 dès le démarrage
for nom in ("grade_1", "grade_2", "hors_norme"):
    LOTS.labels(grade=nom)
app.mount("/metrics", make_asgi_app())
compteur = itertools.count(1)


class Lot(BaseModel):
    humidite: float = Field(ge=0, le=100)
    moisies: float = Field(ge=0, le=100)
    ardoisees: float = Field(ge=0, le=100)


def classer(lot: Lot) -> str:
    if lot.humidite > 8:
        return "hors_norme"
    if lot.moisies <= 3 and lot.ardoisees <= 3:
        return "grade_1"
    if lot.moisies <= 4 and lot.ardoisees <= 8:
        return "grade_2"
    return "hors_norme"


@app.get("/health")
def health():
    if SIMULER_PANNE:
        raise HTTPException(503, "panne simulée")
    return {"status": "ok", "version": APP_VERSION}


@app.post("/classer")
def classer_lot(lot: Lot):
    with DUREE.time():
        time.sleep(random.uniform(0.02, 0.12))  # simule un traitement réel
        if ERREUR_SUR and next(compteur) % ERREUR_SUR == 0:
            REQUETES.labels(code="500").inc()
            raise HTTPException(500, "erreur interne simulée")
        resultat = classer(lot)
    REQUETES.labels(code="200").inc()
    LOTS.labels(grade=resultat).inc()
    return {"grade": resultat, "version": APP_VERSION}
