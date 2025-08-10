# -*- coding: utf-8 -*-
# restaurant_game/catalog.py
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Tuple
from .restaurant import RestaurantType

# -------- Personnel --------
class StaffRole(Enum):
    CREW = "Employé Polyvalent"      # service / caisse / plonge simple
    COOK = "Cuisinier"
    MANAGER = "Manager"

# coût horaire brut simple (V1) ; on affinera plus tard (charges, primes, etc.)
STAFF_HOURLY_COST: Dict[StaffRole, float] = {
    StaffRole.CREW: 13.0,
    StaffRole.COOK: 16.0,
    StaffRole.MANAGER: 22.0,
}

# -------- Ingrédients --------
@dataclass(frozen=True)
class Ingredient:
    name: str
    unit: str
    unit_cost: float  # € par unité (kg, L, pièce…)

# catalogue minimal crédible (V1)
INGREDIENTS: Dict[str, Ingredient] = {
    # communs
    "Pain burger": Ingredient("Pain burger", "pièce", 0.35),
    "Steak haché": Ingredient("Steak haché", "pièce", 1.10),
    "Poulet":      Ingredient("Poulet", "100g", 0.90),
    "Salade":      Ingredient("Salade", "portion", 0.20),
    "Frites":      Ingredient("Frites", "portion", 0.35),
    "Huile":       Ingredient("Huile", "L", 2.00),
    "Cabillaud":   Ingredient("Cabillaud", "100g", 1.80),
    "Saumon":      Ingredient("Saumon", "100g", 2.40),
    "Œufs":        Ingredient("Œufs", "pièce", 0.25),
    "Riz":         Ingredient("Riz", "portion", 0.18),
    "Légumes":     Ingredient("Légumes", "portion", 0.45),
    "Beurre":      Ingredient("Beurre", "10g", 0.08),
}

def get_ingredients() -> Dict[str, Ingredient]:
    return INGREDIENTS

# -------- Recettes simples --------
@dataclass
class SimpleRecipe:
    name: str
    items: List[Tuple[Ingredient, float]]  # (ingrédient, quantité en unités de son unit)
    selling_price: float                   # prix de vente conseillé (on pourra recalculer)
    prep_minutes: int = 5                  # temps de prep (impact capacité plus tard)

def _r(name: str, *pairs: Tuple[str, float], price: float, prep: int = 5) -> SimpleRecipe:
    ings = []
    for ing_name, qty in pairs:
        ing = INGREDIENTS[ing_name]
        ings.append((ing, qty))
    return SimpleRecipe(name=name, items=ings, selling_price=price, prep_minutes=prep)

# Menus par type (V1 simple, on affinera plus tard)
DEFAULT_MENU: Dict[RestaurantType, List[SimpleRecipe]] = {
    RestaurantType.FAST_FOOD: [
        _r("Burger bœuf", ("Pain burger", 1), ("Steak haché", 1), ("Salade", 1), ("Frites", 1), price=9.5, prep=4),
        _r("Tenders poulet", ("Poulet", 1.5), ("Frites", 1), price=8.5, prep=4),
        _r("Salade œuf", ("Salade", 1), ("Œufs", 2), price=7.0, prep=3),
    ],
    RestaurantType.BISTRO: [
        _r("Poulet sauté", ("Poulet", 2.0), ("Légumes", 1), ("Riz", 1), ("Beurre", 2), price=15.0, prep=10),
        _r("Cabillaud rôti", ("Cabillaud", 2.0), ("Légumes", 1), ("Beurre", 2), price=17.0, prep=12),
    ],
    RestaurantType.GASTRO: [
        _r("Saumon mi-cuit", ("Saumon", 2.0), ("Légumes", 1), ("Beurre", 3), price=28.0, prep=15),
        _r("Œuf parfait", ("Œufs", 2), ("Beurre", 2), ("Légumes", 1), price=18.0, prep=12),
    ],
}

def get_default_menu(rt: RestaurantType) -> List[SimpleRecipe]:
    return DEFAULT_MENU[rt]
