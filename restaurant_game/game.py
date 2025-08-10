
# -*- coding: utf-8 -*-
# restaurant_game/game.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Tuple
from .restaurant import Restaurant, RestaurantType
from .data import get_locals_for
from .decisions import TurnDecisions
from .catalog import StaffRole, get_ingredients, get_default_menu

EQUIP_DEFAULT_BY_TYPE = {
    RestaurantType.FAST_FOOD: 80_000.0,
    RestaurantType.BISTRO:    120_000.0,
    RestaurantType.GASTRO:    180_000.0,
}
INITIAL_FUNDS = 30_000.0
DEFAULT_TURNS = 12

@dataclass
class Player:
    name: str
    restaurant: Restaurant

class Game:
    def __init__(self, nb_turns: int = DEFAULT_TURNS) -> None:
        self.nb_turns = nb_turns
        self.players: List[Player] = []
        self.current_turn: int = 0

    # ---------- Installation ----------
    def setup(self) -> None:
        nb = self._ask_int("Nombre de joueurs (1–8) : ", 1, 8)
        for i in range(nb):
            print(f"\n— Joueur {i+1} —")
            rtype = self._ask_restaurant_type()
            local = self._ask_local_for(rtype)

            equip = EQUIP_DEFAULT_BY_TYPE[rtype]
            resto = Restaurant(
                name=f"Resto {i+1}",
                type=rtype,
                local=local,
                funds=INITIAL_FUNDS,
                equipment_invest=equip,
                notoriety=0.5,
                overheads={"autres": 0.0},
            )
            print()
            print(resto.opening_balance_str())
            self.players.append(Player(name=f"J{i+1}", restaurant=resto))

    # ---------- Boucle ----------
    def play(self) -> None:
        for t in range(1, self.nb_turns + 1):
            self.current_turn = t
            print(f"\n===== TOUR {t}/{self.nb_turns} =====")
            decisions: List[Tuple[Player, TurnDecisions]] = []
            for p in self.players:
                d = self.director_office(p)
                decisions.append((p, d))
            self.resolve_turn(decisions)

    # ---------- Bureau du directeur ----------
    def director_office(self, player: Player) -> TurnDecisions:
        r = player.restaurant
        d = TurnDecisions()
        print(f"\n[Bureau du directeur] {player.name} — {r.name} ({r.type.value})")

        while True:
            print("\nActions :")
            print("  1) Embaucher du personnel")
            print("  2) Créer une recette (à partir des modèles)")
            print("  3) Acheter des ingrédients")
            print("  4) Fixer un multiplicateur de prix (ex: 1.10 = +10%)")
            print("  5) Valider les décisions")
            choice = input("  Choix : ").strip()

            if choice == "1":
                self._menu_hires(d)
            elif choice == "2":
                self._menu_new_recipe(r, d)
            elif choice == "3":
                self._menu_purchases(d)
            elif choice == "4":
                self._menu_price_multiplier(d)
            elif choice == "5":
                d.confirmed = True
                break
            else:
                print("  ⚠️  Choix invalide.")

        return d

    # ---- Sous-menus décisions ----
    def _menu_hires(self, d: TurnDecisions) -> None:
        print("\n  Embauches — entre le nombre à recruter (0 pour aucun) :")
        for role in [StaffRole.CREW, StaffRole.COOK, StaffRole.MANAGER]:
            v = self._ask_int(f"    {role.value} : ", 0, 50)
            if v:
                d.hires[role] = d.hires.get(role, 0) + v

    def _menu_new_recipe(self, r: Restaurant, d: TurnDecisions) -> None:
        print("\n  Recettes disponibles (modèles) :")
        templates = get_default_menu(r.type)
        for i, rec in enumerate(templates, start=1):
            print(f"    {i}) {rec.name} — prix conseillé {rec.selling_price:.2f} €")
        k = self._ask_int("  Choisir une recette à ajouter : ", 1, len(templates))
        d.new_recipes.append(templates[k-1])
        print(f"  → Ajouté : {templates[k-1].name}")

    def _menu_purchases(self, d: TurnDecisions) -> None:
        ings = list(get_ingredients().values())
        print("\n  Ingrédients (prix à l'unité de l'‘unit’) :")
        for i, ing in enumerate(ings, start=1):
            print(f"    {i}) {ing.name} — {ing.unit_cost:.2f} €/ {ing.unit}")
        print("  Saisis 0 pour quitter l'achat.")
        while True:
            k = self._ask_int("    Ingrédient n° : ", 0, len(ings))
            if k == 0:
                break
            ing = ings[k-1]
            qty = self._ask_float(f"    Quantité de {ing.name} ({ing.unit}) : ", 0.0, 10_000.0)
            if qty > 0:
                d.purchases[ing] = d.purchases.get(ing, 0.0) + qty

    def _menu_price_multiplier(self, d: TurnDecisions) -> None:
        v = self._ask_float("  Multiplicateur (ex 1.05 = +5%) : ", 0.5, 2.0)
        d.price_multiplier = v
        print(f"  → Prix x {v:.2f}")

    # ---------- Résolution (placeholder stable) ----------
    def resolve_turn(self, decisions: List[Tuple[Player, TurnDecisions]]) -> None:
        print("\n— Résultats du tour — (V1: prochain bloc)")
        for p, d in decisions:
            r = p.restaurant
            # Ici on calculera: demande, ventes, coûts variables (achats/consommés), masse salariale, loyer, autres charges, cash.
            # Pour l’instant: simple récap pour valider le flux.
            print(f"  {r.name}:")
            if d.hires:
                hires_txt = ", ".join(f"{role.value} x{n}" for role, n in d.hires.items())
                print(f"    Embauches: {hires_txt}")
            if d.new_recipes:
                rec_txt = ", ".join(rec.name for rec in d.new_recipes)
                print(f"    Nouvelles recettes: {rec_txt}")
            if d.purchases:
                pur_txt = ", ".join(f"{ing.name} x{qty:g} {ing.unit}" for ing, qty in d.purchases.items())
                print(f"    Achats ingrédients: {pur_txt}")
            print(f"    Multiplicateur prix: x{d.price_multiplier:.2f}")

    # ---------- Aides saisie ----------
    def _ask_int(self, prompt: str, lo: int, hi: int) -> int:
        while True:
            try:
                v = int(input(prompt).strip())
                if lo <= v <= hi:
                    return v
            except Exception:
                pass
            print(f"  ⚠️  Saisis un entier entre {lo} et {hi}.")

    def _ask_float(self, prompt: str, lo: float, hi: float) -> float:
        while True:
            try:
                v = float(input(prompt).replace(",", ".").strip())
                if lo <= v <= hi:
                    return v
            except Exception:
                pass
            print(f"  ⚠️  Saisis un nombre entre {lo} et {hi}.")

    def _ask_restaurant_type(self) -> RestaurantType:
        print("  Types : 1) Fast Food  2) Bistro  3) Gastronomique")
        m = {1: RestaurantType.FAST_FOOD, 2: RestaurantType.BISTRO, 3: RestaurantType.GASTRO}
        while True:
            try:
                v = int(input("  Type de restaurant : ").strip())
                if v in m:
                    return m[v]
            except Exception:
                pass
            print("  ⚠️  Choisis 1, 2 ou 3.")

    def _ask_local_for(self, rtype: RestaurantType):
        locals_ = get_locals_for(rtype)
        for idx, loc in enumerate(locals_, start=1):
            print(f"  {idx}) {loc.nom} — {loc.surface:.0f} m² | cap: {loc.capacite_clients} | loyer: {loc.loyer:.0f}€/mois | fonds: {loc.prix_fond:.0f}€ | visib: {loc.visibilite:.2f}")
        hi = max(1, len(locals_))
        k = self._ask_int("  Choisis un local : ", 1, hi)
        return locals_[k-1]
