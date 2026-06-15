# my_distance - Calcul de distance entre deux points

Application web (Flask) de calcul de distance entre deux points d'un plan a 2
dimensions fournis par l'utilisateur.

Ce depot reprend le projet transmis par le developpeur principal et y applique
une serie de **corrections**. L'etat initial est consultable dans le **premier
commit** de l'historique ; chaque commit suivant retrace une modification
apportee directement au code.

## Arborescence

```
.
├── app.py                    # controleurs Flask (corriges)
├── distance.py               # logique metier : Pythagore (et Haversine a venir)
├── templates/index.html      # interface web (corrigee)
├── tests/
│   ├── test_app.py           # tests d'interaction utilisateur (web + API)
│   └── test_distance.py      # tests unitaires du calcul
├── pyproject.toml            # dependances + config pytest/coverage
├── sonar-project.properties  # config analyse statique SonarQube
└── uv.lock
```

## Lancer le projet

```bash
python -m venv .venv && . .venv/bin/activate    # Windows : .venv\Scripts\activate
pip install flask pytest pytest-cov
python app.py        # http://127.0.0.1:5000
```

## Lancer les tests et la couverture

```bash
pytest --cov=app --cov=distance --cov-branch --cov-report=term-missing
pytest --cov=app --cov=distance --cov-report=xml   # coverage.xml pour SonarQube
```

Resultat : **33 tests, couverture 100 % (lignes et branches)** sur `app.py` et
`distance.py`.

---

## Critique du code initial et actions correctives

Conformement a la consigne, chaque probleme releve dans le code du developpeur
principal est accompagne d'une **action corrective adaptee**, appliquee
directement dans le code de ce depot (voir l'historique git).

### 1. Exactitude (bugs)

| # | Probleme dans le code initial | Action corrective |
|---|-------------------------------|-------------------|
| 1 | **Conversion en `int()`** : les coordonnees decimales (ex. `2.5,3.1`) levent une `ValueError` et renvoient une erreur 500. | Utilisation de `float()` dans `parse_point()`. |
| 2 | **Aucune validation des entrees** : entree manquante (`KeyError`), mal formee ou non numerique -> erreur 500 non maitrisee. | Validation centralisee dans `parse_point()` (leve `ValueError`) ; les controleurs renvoient un **code 400** et un message clair a l'utilisateur. |
| 3 | **`/api/distance` accepte `GET` et `PUT`** alors qu'il lit `request.json` : un GET sans corps fait planter l'endpoint. | Endpoint restreint a `POST` ; un GET renvoie `405 Method Not Allowed`. |
| 4 | **Code mort** : `print(...)` place **apres** un `return` (jamais execute). | Supprime. |
| 5 | **Route `/api`** qui renvoie `{}` sans utilite. | Supprimee. |

### 2. Lisibilite et maintenabilite (code smells)

| # | Probleme dans le code initial | Action corrective |
|---|-------------------------------|-------------------|
| 6 | **Duplication** : le dictionnaire resultat est construit **deux fois** (affichage + historique), avec **deux appels distincts a `datetime.now()`** -> la valeur stockee differe de celle affichee. | Construction unique dans `_record()`, reutilisee partout (principe DRY). |
| 7 | **Nommage incoherent et trompeur** : `apoint` (A) mappe vers `eNd` (fin) et `bpoint` (B) vers `start` (debut), melange camelCase/snake_case, fonction `Calculate` en PascalCase. | Nommage clair et coherent (snake_case, PEP 8) : A = depart, B = arrivee. |
| 8 | **Variables redondantes** : `startPoint = start`, `EndPoint = eNd`, `startPoint` reassigne deux fois de suite. | Variables intermediaires inutiles supprimees. |
| 9 | **Absence de separation des responsabilites** : la formule de distance est ecrite en dur **dans les controleurs**, et **dupliquee** entre l'interface web et l'API. | Logique de calcul extraite dans le module `distance.py`, independant de Flask. |

### 3. Extensibilite (demande metier : Haversine)

| # | Probleme dans le code initial | Action corrective |
|---|-------------------------------|-------------------|
| 10 | La formule de Pythagore est **codee en dur**, rien ne prepare l'extension annoncee a la **formule de Haversine** pour l'echelle planetaire. | `distance.py` expose `euclidean_distance`, `haversine_distance` et un registre `METHODS` + `compute_distance(method=...)` : ajouter une formule = ajouter une entree, sans toucher aux controleurs. |

### 4. Robustesse / etat applicatif

| # | Probleme dans le code initial | Action corrective |
|---|-------------------------------|-------------------|
| 11 | **Etat global mutable** `distances` : en memoire, perdu au redemarrage, non concu pour la concurrence. | Conserve pour rester iso-fonctionnel, mais **encapsule** dans `_record()` et **documente** comme limite a remplacer par une persistance reelle en production. |

### 5. Interface (HTML / UX)

| # | Probleme dans le code initial | Action corrective |
|---|-------------------------------|-------------------|
| 12 | **HTML invalide** : pas de balise `<html>`, `<head>` vide (ni `<title>` ni `charset`). | Structure HTML5 valide, `charset` et `title` ajoutes. |
| 13 | Le resultat s'affiche **meme quand il n'y en a pas** ("Votre resultat est None"). | Affichage conditionnel (`{% if result %}`) ; message d'erreur dedie (`{% if error %}`). |
| 14 | Pas de **retour d'erreur** visible pour l'utilisateur en cas de saisie invalide. | Message d'erreur affiche dans la page, champs `required` et `label` ajoutes (accessibilite). |

### 6. Tests

| # | Probleme dans le code initial | Action corrective |
|---|-------------------------------|-------------------|
| 15 | **Aucun test** alors que l'engagement utilisateur impose une couverture exhaustive. | Campagne de tests **centree interaction utilisateur** (`tests/test_app.py`) + tests unitaires du calcul (`tests/test_distance.py`), cas nominaux **et** cas d'erreur, mutualises via `@pytest.mark.parametrize`. Couverture 100 % lignes et branches. |

---

## Synthese

Le code initial est **fonctionnel sur le cas nominal** (le calcul de `sqrt(2)`
pour A(2,5)/B(1,6) est correct) mais souffre de defauts de **robustesse**
(aucune validation, conversion `int`), de **maintenabilite** (duplication,
nommage, controleurs surcharges) et d'une **absence totale de tests**. Les
corrections rendent l'application plus sure pour l'utilisateur, plus facile a
maintenir, **testee** et **prete pour l'extension Haversine** annoncee.
