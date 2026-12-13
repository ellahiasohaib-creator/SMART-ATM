from database import get_connection
from models import Compte


def authentifier(numero_carte, pin):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, pin, bloquee, tentatives, compte_id FROM carte WHERE numero = %s",
        (numero_carte,)
    )
    carte = cursor.fetchone()

    if carte is None:
        print("Carte inexistante.")
        cursor.close()
        conn.close()
        return None

    carte_id, pin_vrai, bloquee, tentatives, compte_id = carte

    if bloquee:
        print("Cette carte est bloquée.")
        cursor.close()
        conn.close()
        return None

    if pin != pin_vrai:
        tentatives += 1
        if tentatives >= 3:
            cursor.execute(
                "UPDATE carte SET bloquee = TRUE, tentatives = %s WHERE id = %s",
                (tentatives, carte_id)
            )
            print("PIN incorrect 3 fois. Votre carte est bloquée.")
        else:
            cursor.execute(
                "UPDATE carte SET tentatives = %s WHERE id = %s",
                (tentatives, carte_id)
            )
            print(f"PIN incorrect. Il vous reste {3 - tentatives} tentative(s).")
        conn.commit()
        cursor.close()
        conn.close()
        return None

    cursor.execute("UPDATE carte SET tentatives = 0 WHERE id = %s", (carte_id,))
    cursor.execute("SELECT id, numero, solde FROM compte WHERE id = %s", (compte_id,))
    c = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()

    return Compte(c[0], c[1], float(c[2]))
def menu(compte):
    while True:
        print("\n1. Consulter le solde")
        print("2. Dépôt")
        print("3. Retrait")
        print("4. Historique des opérations")
        print("5. Quitter")
        choix = input("Votre choix : ")

        if choix == "1":
            print("Votre solde :", compte.consulter_solde(), "MAD")
        elif choix == "2":
            m = float(input("Montant à déposer : "))
            if compte.deposer(m):
                print("Dépôt effectué avec succès.")
            else:
                print("Erreur : montant invalide.")
        elif choix == "3":
            m = float(input("Montant à retirer : "))
            if compte.retirer(m):
                print("Retrait effectué avec succès.")
            else:
                print("Solde insuffisant ou montant invalide.")
        elif choix == "4":
            operations = compte.historique()
            if not operations:
                print("Aucune opération.")
            else:
                print("\n--- Dernières opérations ---")
                for type_op, montant, date_op in operations:
                    date_txt = date_op.strftime("%d/%m/%Y %H:%M")
                    print(f"{date_txt} | {type_op.capitalize():<8} | {montant} MAD")
        elif choix == "5":
            print("Merci et au revoir !")
            break
        else:
            print("Choix invalide.")
            

if __name__ == "__main__":
    numero_carte = input("Numéro de carte : ")
    pin = input("Code PIN : ")

    compte = authentifier(numero_carte, pin)

    if compte:
        menu(compte)      