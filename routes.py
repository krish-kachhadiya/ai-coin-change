# ============================================================
#  AI-Coin Change — API Routes
#  routes.py — POST /generate  |  GET /history
# ============================================================

from flask import request, jsonify
from coin_engine import get_best_solutions, CURRENCY_COINS, CURRENCY_SYMBOLS
from history_store import save_record, get_history

def register_routes(app):

    # ── POST /generate ──────────────────────────────────────
    @app.route("/generate", methods=["POST"])
    def generate():
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON body provided."}), 400

        try:
            amount = float(data.get("amount", 0))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid amount."}), 400

        if amount <= 0:
            return jsonify({"error": "Amount must be greater than 0."}), 400

        if amount > 10000:
            return jsonify({"error": "Amount too large. Max 10000."}), 400

        currency = str(data.get("currency", "INR")).upper()
        mode     = str(data.get("mode", "balanced")).lower()

        if currency not in CURRENCY_COINS:
            return jsonify({"error": f"Unsupported currency: {currency}"}), 400

        if mode not in ["balanced", "minimum", "high_variety"]:
            mode = "balanced"

        try:
            result = get_best_solutions(amount, currency, mode, num_combinations=5)
        except RuntimeError as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            return jsonify({"error": f"Internal error: {str(e)}"}), 500

        def serialize_combo(combo):
            return {str(k): v for k, v in combo.items()}

        serialized_solutions = []
        for sol in result["solutions"]:
            serialized_solutions.append({
                "combination"   : serialize_combo(sol["combination"]),
                "variety"       : sol["variety"],
                "total_coins"   : sol["total_coins"],
                "max_repetition": sol["max_repetition"],
                "score"         : sol["score"],
            })

        best = result["best"]
        serialized_best = {
            "combination"   : serialize_combo(best["combination"]),
            "variety"       : best["variety"],
            "total_coins"   : best["total_coins"],
            "max_repetition": best["max_repetition"],
            "score"         : best["score"],
        }

        save_record(amount, currency, mode, result["solutions"], result["best"])

        return jsonify({
            "currency" : result["currency"],
            "symbol"   : result["symbol"],
            "amount"   : result["amount"],
            "mode"     : result["mode"],
            "solutions": serialized_solutions,
            "best"     : serialized_best,
        })

    # ── GET /history ─────────────────────────────────────────
    @app.route("/history", methods=["GET"])
    def history():
        return jsonify(get_history())

    # ── GET /currencies ──────────────────────────────────────
    @app.route("/currencies", methods=["GET"])
    def currencies():
        response = {}
        for code, coins in CURRENCY_COINS.items():
            response[code] = {
                "symbol": CURRENCY_SYMBOLS.get(code, ""),
                "coins": coins
            }
        return jsonify(response)