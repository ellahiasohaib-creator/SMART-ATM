import getpass
import sys

from models import Atm, Client, Compte, Carte


def lire_montant(message):
    while True:
        saisie = input(message).strip().replace(",", ".")
        try:
            montant = float(saisie)
        except ValueError:
            print("Erreur : veuillez saisir un nombre valide.")
            continue

        if montant <= 0:
            print("Erreur : le montant doit être supérieur à 0.")
            continue

        return montant


def authentifier(numero_carte, pin):
    carte = Carte.trouver(numero_carte)
    if carte is None:
        print("Carte inexistante.")
        return None

    ok, message = carte.verifier_pin(pin)
    if not ok:
        print(message)
        return None

    compte = Compte.trouver_par_id(carte.compte_id)
    client = Client.trouver_par_id(compte.client_id)
    print(f"\nBienvenue {client.nom_complet()} !")
    return compte


def menu(compte, atm):
    while True:
        print("\n1. Consulter le solde")
        print("2. Dépôt")
        print("3. Retrait")
        print("4. Virement")
        print("5. Historique des opérations")
        print("6. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            print("Votre solde :", compte.consulter_solde(), "MAD")

        elif choix == "2":
            m = lire_montant("Montant à déposer : ")
            ok, message = compte.deposer(m, atm.id)
            print(message)

        elif choix == "3":
            m = lire_montant("Montant à retirer : ")
            ok, message = compte.retirer(m, atm.id)
            print(message)

        elif choix == "4":
            dest = input("Numéro du compte destinataire : ").strip()
            m = lire_montant("Montant à virer : ")
            ok, message = compte.virement(dest, m, atm.id)
            print(message)

        elif choix == "5":
            operations = compte.historique()
            if not operations:
                print("Aucune opération.")
            else:
                print("\n--- Dernières opérations ---")
                for type_op, montant, date_op, code_atm in operations:
                    date_txt = date_op.strftime("%d/%m/%Y %H:%M")
                    atm_txt = code_atm or "-"
                    print(f"{date_txt} | {type_op.capitalize():<14} | {montant} MAD | {atm_txt}")

        elif choix == "6":
            print("Merci et au revoir !")
            break

        else:
            print("Choix invalide.")


def main():
    code_atm = sys.argv[1] if len(sys.argv) > 1 else "ATM001"

    atm = Atm.trouver_par_code(code_atm)
    if atm is None:
        print(f"ATM inconnu : {code_atm}")
        return
    if atm.statut != "actif":
        print("Cet ATM est hors service.")
        return

    print(f"=== {atm.code} - {atm.ville} ({atm.adresse}) ===")
    numero = input("Numéro de carte : ").strip()
    pin = getpass.getpass("Code PIN : ")

    compte = authentifier(numero, pin)
    if compte:
        menu(compte, atm)


if __name__ == "__main__":
    main()