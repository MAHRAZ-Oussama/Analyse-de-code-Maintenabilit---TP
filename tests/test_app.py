"""Campagne de tests centree sur l'interaction utilisateur.

Couvre l'interface web (formulaire) et l'API JSON, cas nominaux et cas
d'erreur (saisies manquantes, incompletes ou non numeriques).
"""

import math

import pytest

import app as app_module
from app import app


@pytest.fixture()
def client():
    app.config.update({"TESTING": True})
    # Historique remis a zero pour garantir l'isolation entre les tests.
    app_module.distances.clear()
    return app.test_client()


# --- Interface web : interaction utilisateur ---


def test_accueil_get_affiche_formulaire_vide(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"<form" in response.data
    # Aucun resultat ne doit s'afficher tant que rien n'est soumis.
    assert b"La distance entre" not in response.data


def test_accueil_post_calcule_la_distance(client):
    response = client.post("/", data={"apoint": "2,5", "bpoint": "1,6"})
    assert response.status_code == 200
    assert b"La distance entre" in response.data
    assert b"1.4142" in response.data  # sqrt(2)


def test_accueil_post_enregistre_historique(client):
    client.post("/", data={"apoint": "0,0", "bpoint": "3,4"})
    assert len(app_module.distances) == 1
    assert app_module.distances[0]["result_distance"] == 5


@pytest.mark.parametrize(
    "form",
    [
        {"apoint": "2,5"},                   # bpoint manquant
        {"apoint": "a,b", "bpoint": "1,6"},  # coordonnees non numeriques
        {"apoint": "2", "bpoint": "1,6"},    # coordonnees incompletes
        {},                                   # tout manquant
    ],
)
def test_accueil_post_saisie_invalide_renvoie_400(client, form):
    response = client.post("/", data=form)
    assert response.status_code == 400
    assert b"Erreur" in response.data


# --- API JSON ---


def test_api_distance_post_valide(client):
    response = client.post(
        "/api/distance", json={"start_point": "2,5", "end_point": "1,6"}
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["result_distance"] == pytest.approx(math.sqrt(2))
    assert body["start_point"] == [2, 5]
    assert body["end_point"] == [1, 6]


@pytest.mark.parametrize(
    "payload",
    [
        {"start_point": "2,5"},
        {"start_point": "x,y", "end_point": "1,6"},
        {},
    ],
)
def test_api_distance_post_invalide_renvoie_400(client, payload):
    response = client.post("/api/distance", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_api_distance_refuse_get(client):
    # GET n'est pas autorise : l'endpoint attend un corps JSON en POST.
    response = client.get("/api/distance")
    assert response.status_code == 405


def test_api_distances_vide(client):
    response = client.get("/api/distances")
    assert response.status_code == 200
    assert response.get_json() == []


def test_api_distances_apres_calcul(client):
    client.post("/api/distance", json={"start_point": "0,0", "end_point": "3,4"})
    body = client.get("/api/distances").get_json()
    assert len(body) == 1
    assert body[0]["result_distance"] == 5
