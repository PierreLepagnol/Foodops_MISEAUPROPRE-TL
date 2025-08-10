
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
        # État interne persistant par restaurant (évite de toucher Restaurant pour l’instant)
        self._menus = {}                 # Restaurant -> List[SimpleRecipe]
        self._staff_counts = {}          # Restaurant -> {StaffRole: int}
        self._price_multiplier = {}      # Restaurant -> float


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
                        # État initial par resto
            self._menus[resto] = get_default_menu(rtype)[:]  # copie du menu par défaut
            self._staff_counts[resto] = {StaffRole.CREW: 0, StaffRole.COOK: 0, StaffRole.MANAGER: 0}
            self._price_multiplier[resto] = 1.0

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
            """
            Moteur de résultats mensuels — V1.1 (simple & crédible)
            -------------------------------------------------------
            Hypothèses clés (documentées dans le code) :
            - CAPACITÉ MENSUELLE = capacité du local (couverts/service) * 30 jours.
              (On raffinera plus tard avec jours d’ouverture / équipes.)
            - DEMANDE = base_par_type * visibilité_local * notoriété * effet_prix * aléa
              avec élasticités par type (fast-food plus sensible au prix en volume).
            - PRIX MOYEN = moyenne du menu * multiplicateur saisi par le joueur.
            - CA = ventes * prix_moyen
            - COÛTS VARIABLES (V1.1) = **achats du mois** saisis par le joueur (compta de caisse).
              👉 Simple pour démarrer. Plus tard : passage en stock + COGS à partir des recettes.
            - MASSE SALARIALE = effectifs cumulés * heures mensuelles * coût horaire
              (les embauches s’ajoutent au cumul et coûtent dès ce mois).
            - CHARGES FIXES = loyer + autres overheads
            - CASH = funds += CA − achats − masse_salariale − charges_fixes
            - NOTORIÉTÉ = petit ajustement selon le taux d’utilisation (remplissage).
            """

        # Paramétrage “méta” (facile à bouger ensuite)
        BASE_DEMAND = {  # volumes “au prix de référence” et notoriété 1.0, visib 1.0
            RestaurantType.FAST_FOOD: 1200,
            RestaurantType.BISTRO:     800,
            RestaurantType.GASTRO:     400,
        }
        ELASTICITY = {  # élasticité-prix en volume (négative)
            RestaurantType.FAST_FOOD: -1.0,
            RestaurantType.BISTRO:    -0.8,
            RestaurantType.GASTRO:    -0.6,
        }
        HOURS_PER_EMP = {  # heures mois (ordre de grandeur)
            StaffRole.CREW: 140,
            StaffRole.COOK: 150,
            StaffRole.MANAGER: 160,
        }

        print("\n— Résultats du tour —")
        for p, d in decisions:
            r = p.restaurant

            # 0) état courant (menu, effectifs, multiplicateur)
            menu = self._menus[r]
            staff = self._staff_counts[r]
            current_mult = self._price_multiplier[r]

            # 1) Appliquer les décisions du mois
            # 1.a) embauches → effectif cumulé
            for role, n in (d.hires or {}).items():
                staff[role] = staff.get(role, 0) + int(n)

            # 1.b) nouvelles recettes (on “clone” l’objet simple pour V1)
            for rec in (d.new_recipes or []):
                menu.append(rec)

            # 1.c) multiplicateur de prix
            if d.price_multiplier and d.price_multiplier > 0:
                current_mult = float(d.price_multiplier)
                self._price_multiplier[r] = current_mult

            # 1.d) achats d’ingrédients (V1.1 = dépense directe ce mois)
            purchases_cost = 0.0
            if d.purchases:
                for ing, qty in d.purchases.items():
                    purchases_cost += max(0.0, qty) * ing.unit_cost
            # NOTE: plus tard, on basculera sur une vraie gestion de stock (achats -> stock, COGS à la vente)

            # 2) Calcul des prix moyens et “prix de référence”
            base_prices = [rec.selling_price for rec in menu] or [10.0]
            base_price_mean = mean(base_prices)                # prix moyen “catalogue”
            sell_price_mean = base_price_mean * current_mult   # prix moyen réellement affiché

            # 3) Capacité & demande
            monthly_capacity = r.local.capacite_clients * 30  # hypothèse simple V1
            base = BASE_DEMAND[r.type]
            # “prix relatif” : >1 si on est plus cher que le catalogue moyen
            price_index = sell_price_mean / max(0.01, base_price_mean)
            # effet prix via élasticité : volume *= price_index ** elasticity
            demand_price_effect = price_index ** ELASTICITY[r.type]
            # visib * notoriété : multiplicateurs directs
            visib = r.local.visibilite
            noto = max(0.1, min(2.0, r.notoriety))
            # aléa doux (±10%)
            noise = random.uniform(0.9, 1.1)

            # Demande mensuelle théorique
            theoretical_demand = base * demand_price_effect * visib * noto * noise

            # 4) Ventes (bornées par capacité)
            sales = int(min(theoretical_demand, monthly_capacity))

            # 5) Recettes & CA (on utilise le prix moyen)
            revenue = sales * sell_price_mean

            # 6) Coûts
            # 6.a) Coûts variables — V1.1 = achats du mois (comptabilité de caisse)
            cogs = purchases_cost

            # 6.b) Masse salariale (effectifs cumulés)
            payroll = 0.0
            for role, count in staff.items():
                hours = HOURS_PER_EMP[role] * max(0, int(count))
                payroll += hours * STAFF_HOURLY_COST[role]

            # 6.c) Charges fixes
            fixed_costs = r.rent + sum(v for v in r.overheads.values())

            # 7) Cash update
            profit = revenue - cogs - payroll - fixed_costs
            r.funds += profit

            # 8) Ajustement de notoriété (retour simple sur remplissage)
            utilisation = 0.0 if monthly_capacity == 0 else sales / monthly_capacity
            r.notoriety = max(0.1, min(2.0, r.notoriety + 0.12 * (utilisation - 0.5)))

            # 9) Affichage résultat (lisible, compact)
            def eur(x: float) -> str:
                return f"{x:,.0f} €".replace(",", " ")

            print(f"  {r.name} — {r.type.value}")
            print(f"    Prix moyen: {sell_price_mean:.2f} €  |  Multipl.: x{current_mult:.2f}")
            print(f"    Demande théorique: {theoretical_demand:,.0f}  |  Ventes: {sales}/{monthly_capacity}")
            print(f"    CA: {eur(revenue)}  |  Achats (V1.1): {eur(cogs)}  |  Masse salariale: {eur(payroll)}  |  Fixes: {eur(fixed_costs)}")
            print(f"    Résultat: {eur(profit)}  |  Trésorerie: {eur(r.funds)}  |  Notoriété: {r.notoriety:.2f}")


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
