import getpass

from models import Administrateur, Atm, Carte, Client, Compte


def connexion_admin():
    for _ in range(3):
        login = input("Login : ").strip()
        mot_de_passe = getpass.getpass("Mot de passe : ")

        admin = Administrateur.trouver_par_login(login)
        if admin and admin.verifier_mot_de_passe(mot_de_passe):
            print(f"\nBienvenue {admin.nom} (administrateur)")
            return admin

        print("Login ou mot de passe incorrect.")

    print("Trop de tentatives. Accès refusé.")
    return None


def chercher_client():
    cin = input("CIN du client : ").strip().upper()
    client = Client.trouver_par_cin(cin)
    if client is None:
        print("Aucun client avec ce CIN.")
    return client


def afficher_clients():
    print(f"\n{'ID':<4} {'Nom complet':<25} {'CIN':<10} {'Compte':<8} {'Solde':>10}")
    print("-" * 62)
    for id_, nom, prenom, cin, numero, solde in Client.liste_avec_comptes():
        nom_complet = f"{prenom} {nom}"
        print(f"{id_:<4} {nom_complet:<25} {cin:<10} {numero or '-':<8} {float(solde or 0):>10.2f}")


def historique_client():
    client = chercher_client()
    if client is None:
        return

    print(f"\nClient : {client.nom_complet()} (CIN {client.cin})")
    for compte in Compte.du_client(client.id):
        print(f"\nCompte {compte.numero} - solde : {compte.consulter_solde()} MAD")
        operations = compte.historique(limite=20)
        if not operations:
            print("  Aucune opération.")
            continue
        for type_op, montant, date_op, code_atm in operations:
            date_txt = date_op.strftime("%d/%m/%Y %H:%M")
            print(f"  {date_txt} | {type_op.capitalize():<14} | {montant} MAD | {code_atm or '-'}")


def changer_pin_carte():
    client = chercher_client()
    if client is None:
        return

    cartes = []
    for compte in Compte.du_client(client.id):
        cartes.extend(Carte.du_compte(compte.id))

    if not cartes:
        print("Ce client n'a aucune carte.")
        return

    print(f"\nCartes de {client.nom_complet()} :")
    for carte in cartes:
        etat = "BLOQUÉE" if carte.bloquee else "active"
        print(f"  {carte.numero} ({etat})")

    numero = input("Numéro de la carte à modifier : ").strip()
    carte = next((c for c in cartes if c.numero == numero), None)
    if carte is None:
        print("Cette carte n'appartient pas à ce client.")
        return

    nouveau = getpass.getpass("Nouveau PIN (4 chiffres) : ")
    confirmation = getpass.getpass("Confirmer le PIN : ")
    if nouveau != confirmation:
        print("Les deux PIN sont différents. Opération annulée.")
        return

    ok, message = carte.changer_pin(nouveau)
    print(message)


def afficher_atm():
    print(f"\n{'Code':<8} {'Ville':<15} {'Statut':<13} {'Opérations':>10}")
    print("-" * 49)
    for code, ville, statut, nb in Atm.statistiques():
        print(f"{code:<8} {ville:<15} {statut:<13} {nb:>10}")


def menu_admin():
    while True:
        print("\n=== ESPACE ADMINISTRATEUR ===")
        print("1. Liste des clients")
        print("2. Historique d'un client")
        print("3. Changer le PIN d'une carte")
        print("4. Liste des ATM")
        print("5. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            afficher_clients()
        elif choix == "2":
            historique_client()
        elif choix == "3":
            changer_pin_carte()
        elif choix == "4":
            afficher_atm()
        elif choix == "5":
            print("Session terminée.")
            break
        else:
            print("Choix invalide.")


def main():
    admin = connexion_admin()
    if admin:
        menu_admin()


if __name__ == "__main__":
    main()