from models import Client, Compte, Carte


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

def menu(compte):
    while True:
        print("\n1. Consulter le solde")
        print("2. Dépôt")
        print("3. Virement")
        print("4. Historique des opérations")
        print("5. Quitter")
        choix = input("Votre choix : ")

        if choix == "1":
            print("Votre solde :", compte.consulter_solde(), "MAD")
        elif choix == "2":
            m = lire_montant("Montant à déposer : ")
            if compte.deposer(m):
                print("Dépôt effectué avec succès.")
            else:
                print("Erreur : montant invalide.")
        elif choix == "3":
            dest = input("Numéro du compte destinataire : ").strip()
            m = lire_montant("Montant à virer : ")
            ok, message = compte.virement(dest, m)
            print(message)
        elif choix == "4":
            operations = compte.historique()
            if not operations:
                print("Aucune opération.")
            else:
                print("\n--- Dernières opérations ---")
                for type_op, montant, date_op in operations:
                    date_txt = date_op.strftime("%d/%m/%Y %H:%M")
                    print(f"{date_txt} | {type_op.capitalize():<14} | {montant} MAD")
        elif choix == "5":
            print("Merci et au revoir !")
            break
        else:
            print("Choix invalide.")



 modif-walid
    if compte:
        menu(compte)      

numero = input("Numéro de carte : ")
pin = input("Code PIN : ")

compte = authentifier(numero, pin)
if compte:
    menu(compte)
 main
