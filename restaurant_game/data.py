# -*- coding: utf-8 -*-
# restaurant_game/data.py
from __future__ import annotations
from typing import Dict, List
from .restaurant import Local, RestaurantType

# Locaux par type — valeurs cohérentes avec le terrain (ordre de grandeur)
LOCALS_BY_TYPE: Dict[RestaurantType, List[Local]] = {
    RestaurantType.FAST_FOOD: [
        Local(nom="Kiosque Campus",   surface=45.0, capacite_clients=40, loyer=2200.0, prix_fond=140_000.0, visibilite=1.10),
        Local(nom="Galerie Marchande", surface=80.0, capacite_clients=80, loyer=4500.0, prix_fond=270_000.0, visibilite=1.30),
    ],
    RestaurantType.BISTRO: [
        Local(nom="Angle République",  surface=60.0, capacite_clients=40, loyer=2500.0, prix_fond=200_000.0, visibilite=1.10),
        Local(nom="Centre Ville",      surface=100.0, capacite_clients=80, loyer=5200.0, prix_fond=260_000.0, visibilite=1.30),
    ],
    RestaurantType.GASTRO: [
        Local(nom="Périphérie Calme",  surface=70.0, capacite_clients=30, loyer=3000.0, prix_fond=300_000.0, visibilite=1.40),
        Local(nom="Quartier Chic",     surface=90.0, capacite_clients=70, loyer=12_000.0, prix_fond=400_000.0, visibilite=1.50),
    ],
}

def get_locals_for(rt: RestaurantType) -> List[Local]:
    """Renvoie la liste des locaux disponibles pour un type donné."""
    return LOCALS_BY_TYPE.get(rt, [])
