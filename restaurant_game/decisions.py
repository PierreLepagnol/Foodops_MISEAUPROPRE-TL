# -*- coding: utf-8 -*-
# restaurant_game/decisions.py
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List
from .catalog import StaffRole, SimpleRecipe, Ingredient

@dataclass
class TurnDecisions:
    hires: Dict[StaffRole, int] = field(default_factory=dict)   # embauches ce tour
    new_recipes: List[SimpleRecipe] = field(default_factory=list)
    purchases: Dict[Ingredient, float] = field(default_factory=dict)  # quantité en unités
    price_multiplier: float = 1.0
    confirmed: bool = False
