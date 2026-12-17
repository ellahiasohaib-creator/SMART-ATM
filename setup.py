import getpass

import merge
import security


def migrer_pins():
    migres = 0
    for carte_id, pin in merge.tous_les_pins():
        if "$" in pin:
            continue
        merge.maj_pin(carte_id, security.hacher(pin))
        migres += 1
    print(f"{migres} PIN migré(s) vers le format haché.")


def creer_admin():
    nom = input("Nom de l'administrateur : ").strip()
    login = input("Login : ").strip()

    if merge.admin_par_login(login):
        print("Ce login existe déjà.")
        return

    mot_de_passe = getpass.getpass("Mot de passe : ")
    confirmation = getpass.getpass("Confirmer le mot de passe : ")
    if mot_de_passe != confirmation or len(mot_de_passe) < 6:
        print("Mots de passe différents ou trop courts (6 caractères minimum).")
        return

    merge.creer_admin(nom, login, security.hacher(mot_de_passe))
    print("Administrateur créé.")


if __name__ == "__main__":
    migrer_pins()
    creer_admin()