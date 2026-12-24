from flask import Flask, jsonify, render_template, request

import api
import donnees

app = Flask(__name__)


def etat(seance):
    return jsonify(seance=seance, volume=donnees.volume_total(seance))


@app.errorhandler(api.ErreurAPI)
def erreur_api(erreur):
    return jsonify(erreur=str(erreur)), 502


@app.errorhandler(ValueError)
def erreur_saisie(erreur):
    return jsonify(erreur=str(erreur)), 400


@app.errorhandler(OSError)
def erreur_fichier(erreur):
    return jsonify(erreur="Impossible d'écrire dans le fichier."), 500


@app.get("/")
def accueil():
    return render_template("index.html")


@app.get("/api/categories")
def categories():
    return jsonify(api.categories())


@app.get("/api/exercices/<int:categorie_id>")
def exercices(categorie_id):
    return jsonify(api.exercices(categorie_id))


@app.get("/api/seance")
def seance():
    liste = donnees.charger()
    mot = request.args.get("q", "")
    return etat(donnees.rechercher(liste, mot))


@app.post("/api/seance")
def ajouter():
    d = request.get_json(silent=True) or {}
    exercice = d.get("exercice")
    if not isinstance(exercice, dict) or not {"id", "nom", "categorie"} <= exercice.keys():
        raise ValueError("Exercice invalide.")
    liste = donnees.charger()
    donnees.ajouter(liste, exercice, d.get("series"), d.get("repetitions"), d.get("poids"))
    return etat(liste)


@app.delete("/api/seance/<int:identifiant>")
def supprimer(identifiant):
    liste = donnees.charger()
    if not donnees.supprimer(liste, identifiant):
        return jsonify(erreur="Exercice introuvable."), 404
    return etat(liste)


if __name__ == "__main__":
    app.run(debug=False)
