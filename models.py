from database import get_connection


class Compte:
    def __init__(self, id, numero, solde):
        self.id = id
        self.numero = numero
        self.solde = solde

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
        if montant <= 0 or montant > self.solde:
            return False

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE compte SET solde = solde - %s WHERE id = %s",
            (montant, self.id)
        )
        cursor.execute(
            "INSERT INTO operation (type, montant, compte_id) VALUES (%s, %s, %s)",
            ("retrait", montant, self.id)
        )

        conn.commit()
        cursor.close()
        conn.close()

        self.solde -= montant
        return True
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