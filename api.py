import html
import re

import requests

BASE = "https://wger.de/api/v2"


class ErreurAPI(Exception):
    pass


def _get(chemin, params):
    try:
        reponse = requests.get(f"{BASE}/{chemin}/", params=params, timeout=10)
        reponse.raise_for_status()
        return reponse.json()["results"]
    except requests.ConnectionError:
        raise ErreurAPI("Pas de connexion internet.")
    except requests.Timeout:
        raise ErreurAPI("L'API met trop de temps à répondre.")
    except (requests.RequestException, ValueError, KeyError):
        raise ErreurAPI("Réponse invalide de l'API.")


def categories():
    return [{"id": c["id"], "nom": c["name"]} for c in _get("exercisecategory", {})]


def exercices(categorie_id):
    resultats = _get("exerciseinfo", {"category": categorie_id, "limit": 30})
    liste = []
    for e in resultats:
        textes = [t for t in e.get("translations", []) if t.get("language") == 2]
        if not textes:
            continue
        description = re.sub(r"<[^>]+>", " ", textes[0].get("description") or "")
        images = e.get("images") or []
        liste.append({
            "id": e["id"],
            "nom": textes[0]["name"],
            "categorie": e["category"]["name"],
            "materiel": ", ".join(m["name"] for m in e.get("equipment", [])) or "aucun",
            "description": " ".join(html.unescape(description).split()),
            "image": images[0]["image"] if images else "",
        })
    return liste
