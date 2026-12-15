from database import get_connection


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
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nom, prenom, cin FROM client WHERE id = %s",
            (client_id,)
        )
        ligne = cursor.fetchone()
        cursor.close()
        conn.close()

        if ligne is None:
            return None
        return cls(ligne[0], ligne[1], ligne[2], ligne[3])      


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
    def trouver(cls, numero):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, numero, pin, bloquee, tentatives, compte_id "
            "FROM carte WHERE numero = %s",
            (numero,)
        )
        ligne = cursor.fetchone()
        cursor.close()
        conn.close()

        if ligne is None:
            return None
        return cls(ligne[0], ligne[1], ligne[2], bool(ligne[3]), ligne[4], ligne[5])

    def verifier_pin(self, pin):
        if self.bloquee:
            return False, "Cette carte est bloquée."

        conn = get_connection()
        cursor = conn.cursor()

        try:
            if pin != self.pin:
                self.tentatives += 1
                if self.tentatives >= Carte.MAX_TENTATIVES:
                    self.bloquee = True
                    message = "PIN incorrect 3 fois. Votre carte est bloquée."
                else:
                    restantes = Carte.MAX_TENTATIVES - self.tentatives
                    message = f"PIN incorrect. Il vous reste {restantes} tentative(s)."

                cursor.execute(
                    "UPDATE carte SET bloquee = %s, tentatives = %s WHERE id = %s",
                    (self.bloquee, self.tentatives, self.id)
                )
                conn.commit()
                return False, message

            self.tentatives = 0
            cursor.execute(
                "UPDATE carte SET tentatives = 0 WHERE id = %s",
                (self.id,)
            )
            conn.commit()
            return True, "Authentification réussie."

        finally:
            cursor.close()
            conn.close()


class Compte:
    def __init__(self, id, numero, solde, client_id):
        self.id = id
        self.numero = numero
        self.solde = solde
        self.client_id = client_id

    @classmethod
    def trouver_par_id(cls, compte_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, numero, solde, client_id FROM compte WHERE id = %s",
            (compte_id,)
        )
        ligne = cursor.fetchone()
        cursor.close()
        conn.close()

        if ligne is None:
            return None
        return cls(ligne[0], ligne[1], float(ligne[2]), ligne[3])

    def consulter_solde(self):
        return self.solde

    def deposer(self, montant):
        if montant <= 0:
            return False

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE compte SET solde = solde + %s WHERE id = %s",
            (montant, self.id)
        )
        cursor.execute(
            "INSERT INTO operation (type, montant, compte_id) VALUES (%s, %s, %s)",
            ("depot", montant, self.id)
        )

        conn.commit()
        cursor.close()
        conn.close()

        self.solde += montant
        return True
    def retirer(self, montant):
        if montant <= 0:
            return False, "Montant invalide."

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT solde FROM compte WHERE id = %s", (self.id,))
            solde_actuel = float(cursor.fetchone()[0])
            if montant > solde_actuel:
                return False, "Solde insuffisant."

            cursor.execute(
                "UPDATE compte SET solde = solde - %s WHERE id = %s",
                (montant, self.id)
            )
            cursor.execute(
                "INSERT INTO operation (type, montant, compte_id) VALUES (%s, %s, %s)",
                ("retrait", montant, self.id)
            )

            conn.commit()
            self.solde = solde_actuel - montant
            return True, "Retrait effectué avec succès."

        except Exception as e:
            conn.rollback()
            return False, f"Erreur, opération annulée : {e}"

        finally:
            cursor.close()
            conn.close()
            
    def virement(self, numero_dest, montant):
        if montant <= 0:
            return False, "Montant invalide."
        if numero_dest == self.numero:
            return False, "Impossible de faire un virement vers le même compte."

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT id FROM compte WHERE numero = %s", (numero_dest,))
            dest = cursor.fetchone()
            if dest is None:
                return False, "Compte destinataire introuvable."
            dest_id = dest[0]

            cursor.execute("SELECT solde FROM compte WHERE id = %s", (self.id,))
            solde_actuel = float(cursor.fetchone()[0])
            if montant > solde_actuel:
                return False, "Solde insuffisant."

            cursor.execute(
                "UPDATE compte SET solde = solde - %s WHERE id = %s",
                (montant, self.id)
            )
            cursor.execute(
                "UPDATE compte SET solde = solde + %s WHERE id = %s",
                (montant, dest_id)
            )
            cursor.execute(
                "INSERT INTO operation (type, montant, compte_id) VALUES (%s, %s, %s)",
                ("virement_emis", montant, self.id)
            )
            cursor.execute(
                "INSERT INTO operation (type, montant, compte_id) VALUES (%s, %s, %s)",
                ("virement_recu", montant, dest_id)
            )

            conn.commit()
            self.solde = solde_actuel - montant
            return True, "Virement effectué avec succès."

        except Exception as e:
            conn.rollback()
            return False, f"Erreur, opération annulée : {e}"

        finally:
            cursor.close()
            conn.close()

    def historique(self, limite=10):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT type, montant, date_op FROM operation "
            "WHERE compte_id = %s ORDER BY date_op DESC, id DESC LIMIT %s",
            (self.id, limite)
        )
        operations = cursor.fetchall()

        cursor.close()
        conn.close()
        return operations