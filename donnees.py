import json
import os

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def charger():
    try:
        with open(FICHIER, encoding="utf-8") as f:
            seance = json.load(f)
        if not isinstance(seance, list):
            raise ValueError
        return seance
    except FileNotFoundError:
        return []
    except (ValueError, OSError):
        if os.path.exists(FICHIER):
            os.replace(FICHIER, FICHIER + ".bak")
        return []


def sauvegarder(seance):
    with open(FICHIER, "w", encoding="utf-8") as f:
        json.dump(seance, f, ensure_ascii=False, indent=2)


def _entier(valeur, mini, maxi, nom):
    try:
        nombre = int(valeur)
    except (ValueError, TypeError):
        raise ValueError(f"{nom} : entrez un nombre entier.")
    if not mini <= nombre <= maxi:
        raise ValueError(f"{nom} : valeur entre {mini} et {maxi}.")
    return nombre


def ajouter(seance, exercice, series, repetitions, poids):
    try:
        poids = float(str(poids).replace(",", "."))
    except ValueError:
        raise ValueError("Poids : entrez un nombre.")
    if not 0 <= poids <= 500:
        raise ValueError("Poids : valeur entre 0 et 500.")
    if any(e["id"] == exercice["id"] for e in seance):
        raise ValueError("Cet exercice est déjà dans la séance.")
    seance.append({
        "id": exercice["id"],
        "nom": str(exercice["nom"]),
        "categorie": str(exercice["categorie"]),
        "series": _entier(series, 1, 20, "Séries"),
        "repetitions": _entier(repetitions, 1, 100, "Répétitions"),
        "poids": poids,
    })
    sauvegarder(seance)


def rechercher(seance, mot):
    mot = mot.strip().lower()
    return [e for e in seance if mot in e["nom"].lower() or mot in e["categorie"].lower()]


def supprimer(seance, identifiant):
    for e in seance:
        if e["id"] == identifiant:
            seance.remove(e)
            sauvegarder(seance)
            return True
    return False


def volume_total(seance):
    return sum(e["series"] * e["repetitions"] * e["poids"] for e in seance)
