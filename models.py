import merge
import security


class Client:
    def __init__(self, id, nom, prenom, cin):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.cin = cin

    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @classmethod
    def trouver_par_id(cls, client_id):
        ligne = merge.client_par_id(client_id)
        if ligne is None:
            return None
        return cls(*ligne)

    @classmethod
    def trouver_par_cin(cls, cin):
        ligne = merge.client_par_cin(cin)
        if ligne is None:
            return None
        return cls(*ligne)

    @staticmethod
    def liste_avec_comptes():
        return merge.tous_les_clients()


class Carte:
    MAX_TENTATIVES = 3

    def __init__(self, id, numero, pin, bloquee, tentatives, compte_id):
        self.id = id
        self.numero = numero
        self.pin = pin
        self.bloquee = bloquee
        self.tentatives = tentatives
        self.compte_id = compte_id

    @classmethod
    def _depuis_ligne(cls, ligne):
        return cls(ligne[0], ligne[1], ligne[2], bool(ligne[3]), ligne[4], ligne[5])

    @classmethod
    def trouver(cls, numero):
        ligne = merge.carte_par_numero(numero)
        if ligne is None:
            return None
        return cls._depuis_ligne(ligne)

    @classmethod
    def du_compte(cls, compte_id):
        return [cls._depuis_ligne(l) for l in merge.cartes_du_compte(compte_id)]

    def verifier_pin(self, pin):
        if self.bloquee:
            return False, "Cette carte est bloquée."

        if not security.verifier(pin, self.pin):
            self.tentatives += 1
            if self.tentatives >= Carte.MAX_TENTATIVES:
                self.bloquee = True
                message = "PIN incorrect 3 fois. Votre carte est bloquée."
            else:
                restantes = Carte.MAX_TENTATIVES - self.tentatives
                message = f"PIN incorrect. Il vous reste {restantes} tentative(s)."

            merge.maj_tentatives(self.id, self.bloquee, self.tentatives)
            return False, message

        self.tentatives = 0
        merge.reset_tentatives(self.id)
        return True, "Authentification réussie."

    def changer_pin(self, nouveau_pin):
        if not (nouveau_pin.isdigit() and len(nouveau_pin) == 4):
            return False, "Le PIN doit contenir exactement 4 chiffres."

        pin_hache = security.hacher(nouveau_pin)
        merge.changer_pin(self.id, pin_hache)

        self.pin = pin_hache
        self.bloquee = False
        self.tentatives = 0
        return True, "PIN modifié. La carte est débloquée."


class Compte:
    def __init__(self, id, numero, solde, client_id):
        self.id = id
        self.numero = numero
        self.solde = solde
        self.client_id = client_id

    @classmethod
    def _depuis_ligne(cls, ligne):
        return cls(ligne[0], ligne[1], float(ligne[2]), ligne[3])

    @classmethod
    def trouver_par_id(cls, compte_id):
        ligne = merge.compte_par_id(compte_id)
        if ligne is None:
            return None
        return cls._depuis_ligne(ligne)

    @classmethod
    def trouver_par_numero(cls, numero):
        ligne = merge.compte_par_numero(numero)
        if ligne is None:
            return None
        return cls._depuis_ligne(ligne)

    @classmethod
    def du_client(cls, client_id):
        return [cls._depuis_ligne(l) for l in merge.comptes_du_client(client_id)]

    def consulter_solde(self):
        self.solde = merge.solde_compte(self.id)
        return self.solde

    def deposer(self, montant, atm_id):
        if montant <= 0:
            return False, "Montant invalide."
        try:
            merge.deposer(self.id, montant, atm_id)
        except Exception as e:
            return False, f"Erreur, opération annulée : {e}"

        self.solde += montant
        return True, "Dépôt effectué avec succès."

    def retirer(self, montant, atm_id):
        if montant <= 0:
            return False, "Montant invalide."
        try:
            ok = merge.retirer(self.id, montant, atm_id)
        except Exception as e:
            return False, f"Erreur, opération annulée : {e}"

        if not ok:
            return False, "Solde insuffisant."

        self.solde -= montant
        return True, "Retrait effectué avec succès."

    def virement(self, numero_dest, montant, atm_id):
        if montant <= 0:
            return False, "Montant invalide."
        if numero_dest == self.numero:
            return False, "Impossible de faire un virement vers le même compte."

        dest = merge.compte_par_numero(numero_dest)
        if dest is None:
            return False, "Compte destinataire introuvable."

        try:
            ok = merge.virement(self.id, dest[0], montant, atm_id)
        except Exception as e:
            return False, f"Erreur, opération annulée : {e}"

        if not ok:
            return False, "Solde insuffisant."

        self.solde -= montant
        return True, "Virement effectué avec succès."

    def historique(self, limite=10):
        return merge.historique_compte(self.id, limite)


class Atm:
    def __init__(self, id, code, ville, adresse, statut):
        self.id = id
        self.code = code
        self.ville = ville
        self.adresse = adresse
        self.statut = statut

    @classmethod
    def trouver_par_code(cls, code):
        ligne = merge.atm_par_code(code)
        if ligne is None:
            return None
        return cls(*ligne)

    @staticmethod
    def statistiques():
        return merge.statistiques_atm()


class Administrateur:
    def __init__(self, id, nom, login, mot_de_passe):
        self.id = id
        self.nom = nom
        self.login = login
        self.mot_de_passe = mot_de_passe

    @classmethod
    def trouver_par_login(cls, login):
        ligne = merge.admin_par_login(login)
        if ligne is None:
            return None
        return cls(*ligne)

    def verifier_mot_de_passe(self, mot_de_passe):
        return security.verifier(mot_de_passe, self.mot_de_passe)