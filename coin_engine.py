# ============================================================
#  AI-Coin Change — Core Engine
#  coin_engine.py — Greedy (Min) + Random (Variety) Logic
# ============================================================

import random
from typing import Dict, List, Tuple

# ── Updated Coin denominations (Added ₹20 for INR) ──
CURRENCY_COINS: Dict[str, List[float]] = {
    "INR": [20, 10, 5, 2, 1], 
    "USD": [1, 0.5, 0.25, 0.1, 0.05, 0.01],
    "EUR": [2, 1, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01],
}

CURRENCY_SYMBOLS: Dict[str, str] = {
    "INR": "₹",
    "USD": "$",
    "EUR": "€",
}

def generate_solution(
    amount: float,
    coins: List[float],
    mode: str = "balanced",
    max_attempts: int = 800,
    num_combinations: int = 5
) -> List[Dict[float, int]]:
    """
    Generates combinations. If mode is 'minimum', it leads with a greedy result.
    """
    factor = _get_factor(coins)
    int_amount = round(amount * factor)
    int_coins  = sorted([round(c * factor) for c in coins], reverse=True)

    results: List[Dict[float, int]] = []
    seen: set = set()
    attempts = 0

    # ── Strategy: If 'minimum', force the first result to be the Greedy optimal ──
    if mode == "minimum":
        greedy_int = _attempt_combo(int_amount, int_coins, "minimum")
        if greedy_int:
            combo = {round(k / factor, 2): v for k, v in greedy_int.items()}
            results.append(combo)
            seen.add(tuple(sorted(combo.items())))

    while len(results) < num_combinations and attempts < max_attempts:
        attempts += 1
        combo_int = _attempt_combo(int_amount, int_coins, mode)
        if combo_int is None:
            continue

        combo = {round(k / factor, 2): v for k, v in combo_int.items()}
        key = tuple(sorted(combo.items()))

        if key in seen:
            continue

        # Reject if one coin dominates > 92% (preventing boring 1-coin-only results)
        total = sum(combo.values())
        max_c = max(combo.values())
        if total > 10 and (max_c / total) > 0.92:
            continue

        seen.add(key)
        results.append(combo)

    return results

def _attempt_combo(int_amount: int, int_coins: List[int], mode: str) -> Dict[int, int] | None:
    """
    The Logic Split:
    - Minimum: Pure Greedy (Deterministic)
    - Others: Randomized (Variety)
    """
    remaining = int_amount
    combo: Dict[int, int] = {}

    if mode == "minimum":
        # ── GREEDY APPROACH ──
        # Always pick largest available coins first
        for coin in sorted(int_coins, reverse=True):
            if remaining <= 0: break
            count = remaining // coin
            if count > 0:
                combo[coin] = count
                remaining -= coin * count
    else:
        # ── RANDOMIZED APPROACH (Balanced / High Variety) ──
        shuffled = int_coins[:]
        if mode == "high_variety":
            random.shuffle(shuffled)
        else: # balanced
            random.shuffle(shuffled[:2]) # Small wiggle at the top

        for coin in shuffled:
            if remaining <= 0 or coin > remaining: continue
            
            max_possible = remaining // coin
            if mode == "high_variety":
                count = random.randint(1, max(1, max_possible // 3))
            else: # balanced
                count = random.randint(1, max(1, max_possible // 2))
            
            combo[coin] = count
            remaining -= coin * count

        # Final cleanup for randomized modes to ensure we hit exactly 0
        if remaining > 0:
            smallest = min(int_coins)
            if remaining % smallest == 0:
                combo[smallest] = combo.get(smallest, 0) + (remaining // smallest)
                remaining = 0

    return combo if remaining == 0 else None

def _get_factor(coins: List[float]) -> int:
    max_decimals = max(len(str(c).split(".")[-1]) if "." in str(c) else 0 for c in coins)
    return 10 ** max_decimals

def score_distribution(combo: Dict[float, int]) -> Dict:
    variety       = len(combo)
    total_coins   = sum(combo.values())
    max_rep       = max(combo.values()) if combo else 0
    score = (variety * 10) - total_coins - (max_rep * 2)

    return {
        "combination"   : combo,
        "variety"       : variety,
        "total_coins"   : total_coins,
        "max_repetition": max_rep,
        "score"         : score,
    }

def get_best_solutions(amount: float, currency: str = "INR", mode: str = "balanced", num_combinations: int = 5) -> Dict:
    currency = currency.upper()
    coins = CURRENCY_COINS[currency]
    symbol = CURRENCY_SYMBOLS[currency]

    combos = generate_solution(amount, coins, mode, num_combinations=num_combinations)
    if not combos:
        raise RuntimeError(f"Could not generate combinations for {symbol}{amount}.")

    scored = [score_distribution(c) for c in combos]
    scored.sort(key=lambda x: x["score"], reverse=True)

    return {
        "currency": currency, "symbol": symbol, "amount": amount,
        "mode": mode, "solutions": scored, "best": scored[0]
    }