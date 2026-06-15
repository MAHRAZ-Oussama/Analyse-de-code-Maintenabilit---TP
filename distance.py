"""Logique metier du calcul de distance entre deux points.

Ce module est volontairement separe des controleurs Flask (separation des
responsabilites). Il est concu pour etre etendu : aujourd'hui la distance
euclidienne (theoreme de Pythagore) pour les petites aires, demain la
distance de Haversine pour les distances a l'echelle de la planete.
"""

from math import asin, cos, radians, sin, sqrt

# Rayon moyen de la Terre, utilise par la formule de Haversine.
EARTH_RADIUS_KM = 6371.0


def parse_point(raw):
    """Convertit une chaine "x,y" en couple de coordonnees (float, float).

    Leve ValueError si l'entree est absente, incomplete ou non numerique,
    afin que l'appelant puisse renvoyer une erreur claire a l'utilisateur.
    """
    if raw is None:
        raise ValueError("coordonnees manquantes")
    parts = raw.split(",")
    if len(parts) < 2:
        raise ValueError(
            "un point doit contenir deux coordonnees separees par une virgule"
        )
    try:
        return (float(parts[0]), float(parts[1]))
    except ValueError as exc:
        raise ValueError("les coordonnees doivent etre numeriques") from exc


def euclidean_distance(start, end):
    """Distance euclidienne (theoreme de Pythagore) entre deux points 2D."""
    return sqrt((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2)


def haversine_distance(start, end):
    """Distance de Haversine en km entre deux points (latitude, longitude).

    Prevue pour l'extension a l'echelle planetaire.
    """
    lat1, lon1 = radians(start[0]), radians(start[1])
    lat2, lon2 = radians(end[0]), radians(end[1])
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    a = sin(delta_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


# Registre des methodes de calcul : ajouter une formule = ajouter une entree.
METHODS = {
    "euclidean": euclidean_distance,
    "haversine": haversine_distance,
}


def compute_distance(start, end, method="euclidean"):
    """Calcule la distance entre deux points selon la methode demandee."""
    if method not in METHODS:
        raise ValueError(f"methode de calcul inconnue : {method}")
    return METHODS[method](start, end)
