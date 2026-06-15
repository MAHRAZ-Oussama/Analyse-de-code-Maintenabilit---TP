"""Application web de calcul de distance entre deux points d'un plan 2D.

Version corrigee : les controleurs Flask ne contiennent plus de logique de
calcul ni de duplication ; celle-ci est deleguee au module `distance`.
"""

from datetime import datetime

from flask import Flask, jsonify, render_template, request

from distance import compute_distance, parse_point

app = Flask("my_distance")

# Historique des calculs (en memoire ; a remplacer par une persistance reelle
# en production : la liste est perdue au redemarrage et n'est pas partagee).
distances = []


def _record(start, end):
    """Calcule la distance, enregistre l'historique et renvoie le resultat.

    Centralise la construction du resultat pour eviter toute duplication
    entre l'interface web et l'API.
    """
    result = {
        "requested_at": datetime.now(),
        "result_distance": compute_distance(start, end),
        "start_point": list(start),
        "end_point": list(end),
    }
    distances.append(result)
    return result


@app.route("/", methods=["GET", "POST"])
def html_calculate():
    if request.method == "GET":
        return render_template("index.html", result=None, error=None)
    try:
        start = parse_point(request.form.get("apoint"))
        end = parse_point(request.form.get("bpoint"))
    except ValueError as exc:
        return render_template("index.html", result=None, error=str(exc)), 400
    result = _record(start, end)
    return render_template("index.html", result=result, error=None)


@app.route("/api/distances", methods=["GET"])
def already_calculated():
    return jsonify(distances)


@app.route("/api/distance", methods=["POST"])
def calculate():
    payload = request.get_json(silent=True) or {}
    try:
        start = parse_point(payload.get("start_point"))
        end = parse_point(payload.get("end_point"))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(_record(start, end))


if __name__ == "__main__":
    app.run(debug=True)
