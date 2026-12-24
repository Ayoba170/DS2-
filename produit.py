import api
import donnees


def afficher(liste):
    if not liste:
        print("Aucun exercice trouvé.")
    for e in liste:
        print(f"[{e['id']}] {e['nom']} ({e['categorie']}) : {e['series']} x {e['repetitions']} à {e['poids']} kg")


def choisir(liste, titre):
    for numero, element in enumerate(liste, 1):
        print(f"{numero}. {element['nom']}")
    try:
        numero = int(input(titre))
        if numero < 1:
            raise IndexError
        return liste[numero - 1]
    except (ValueError, IndexError):
        raise ValueError("Choix invalide.")


def ajouter(seance):
    categorie = choisir(api.categories(), "Numéro de la catégorie : ")
    exercices = api.exercices(categorie["id"])
    if not exercices:
        print("Aucun exercice trouvé.")
        return
    exercice = choisir(exercices, "Numéro de l'exercice : ")
    donnees.ajouter(seance, exercice, input("Séries : "), input("Répétitions : "), input("Poids (kg) : "))
    print("Exercice ajouté.")


def menu():
    seance = donnees.charger()
    while True:
        print("\n1. Afficher  2. Ajouter  3. Rechercher  4. Supprimer  5. Quitter")
        try:
            choix = input("Votre choix : ").strip()
            if choix == "1":
                afficher(seance)
                print(f"Volume total : {donnees.volume_total(seance):.0f} kg")
            elif choix == "2":
                ajouter(seance)
            elif choix == "3":
                afficher(donnees.rechercher(seance, input("Nom ou catégorie : ")))
            elif choix == "4":
                supprime = donnees.supprimer(seance, int(input("Identifiant : ")))
                print("Supprimé." if supprime else "Exercice introuvable.")
            elif choix == "5":
                break
            else:
                print("Choix invalide.")
        except (api.ErreurAPI, ValueError) as erreur:
            print(f"Erreur : {erreur}")
        except OSError:
            print("Erreur : impossible d'écrire dans le fichier.")
        except (KeyboardInterrupt, EOFError):
            break
    print("Au revoir.")


if __name__ == "__main__":
    menu()
