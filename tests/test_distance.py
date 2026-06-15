"""Tests unitaires de la logique metier (module distance)."""

import math

import pytest

from distance import (
    compute_distance,
    euclidean_distance,
    haversine_distance,
    parse_point,
)


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("2,5", (2.0, 5.0)),
        ("1,6", (1.0, 6.0)),
        ("2.5,-3.5", (2.5, -3.5)),
        ("1,2,3", (1.0, 2.0)),  # les coordonnees au-dela de la 2e sont ignorees
    ],
)
def test_parse_point_valide(raw, expected):
    assert parse_point(raw) == expected


@pytest.mark.parametrize("raw", [None, "", "2", "a,b", "2,", "2,b"])
def test_parse_point_invalide(raw):
    with pytest.raises(ValueError):
        parse_point(raw)


def test_euclidean_distance_exemple_enonce():
    # A(2,5), B(1,6) -> sqrt(2) d'apres l'enonce
    assert euclidean_distance((2, 5), (1, 6)) == pytest.approx(math.sqrt(2))


def test_euclidean_distance_symetrique():
    assert euclidean_distance((2, 5), (1, 6)) == euclidean_distance((1, 6), (2, 5))


def test_euclidean_distance_meme_point_vaut_zero():
    assert euclidean_distance((3, 3), (3, 3)) == 0


def test_euclidean_distance_decimaux():
    assert euclidean_distance((0.0, 0.0), (3.0, 4.0)) == 5.0


def test_haversine_meme_point_vaut_zero():
    assert haversine_distance((48.85, 2.35), (48.85, 2.35)) == pytest.approx(0)


def test_haversine_paris_londres():
    # Distance reelle Paris <-> Londres : environ 343 km
    distance = haversine_distance((48.8566, 2.3522), (51.5074, -0.1278))
    assert distance == pytest.approx(343, abs=10)


def test_compute_distance_defaut_euclidienne():
    assert compute_distance((0, 0), (3, 4)) == 5


def test_compute_distance_methode_haversine():
    attendu = haversine_distance((0, 0), (0, 1))
    assert compute_distance((0, 0), (0, 1), method="haversine") == attendu


def test_compute_distance_methode_inconnue():
    with pytest.raises(ValueError):
        compute_distance((0, 0), (1, 1), method="manhattan")
