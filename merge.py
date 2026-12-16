from database import get_connection


# =====================================================
#  Fonctions génériques (utilisées par toutes les autres)
# =====================================================

def _lire_un(sql, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()


def _lire_tout(sql, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def _ecrire(sql, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        conn.commit()
    finally:
        cursor.close()
        conn.close()


# =====================================================
#  CLIENT
# =====================================================

def client_par_id(client_id):
    return _lire_un(
        "SELECT id, nom, prenom, cin FROM client WHERE id = %s",
        (client_id,)
    )


def client_par_cin(cin):
    return _lire_un(
        "SELECT id, nom, prenom, cin FROM client WHERE cin = %s",
        (cin,)
    )


def tous_les_clients():
    return _lire_tout(
        "SELECT cl.id, cl.nom, cl.prenom, cl.cin, co.numero, co.solde "
        "FROM client cl LEFT JOIN compte co ON co.client_id = cl.id "
        "ORDER BY cl.id"
    )


# =====================================================
#  CARTE
# =====================================================

def carte_par_numero(numero):
    return _lire_un(
        "SELECT id, numero, pin, bloquee, tentatives, compte_id "
        "FROM carte WHERE numero = %s",
        (numero,)
    )


def cartes_du_compte(compte_id):
    return _lire_tout(
        "SELECT id, numero, pin, bloquee, tentatives, compte_id "
        "FROM carte WHERE compte_id = %s ORDER BY id",
        (compte_id,)
    )


def tous_les_pins():
    return _lire_tout("SELECT id, pin FROM carte")


def maj_tentatives(carte_id, bloquee, tentatives):
    _ecrire(
        "UPDATE carte SET bloquee = %s, tentatives = %s WHERE id = %s",
        (bloquee, tentatives, carte_id)
    )


def reset_tentatives(carte_id):
    _ecrire(
        "UPDATE carte SET tentatives = 0 WHERE id = %s",
        (carte_id,)
    )


def maj_pin(carte_id, pin_hache):
    _ecrire(
        "UPDATE carte SET pin = %s WHERE id = %s",
        (pin_hache, carte_id)
    )


def changer_pin(carte_id, pin_hache):
    _ecrire(
        "UPDATE carte SET pin = %s, bloquee = 0, tentatives = 0 WHERE id = %s",
        (pin_hache, carte_id)
    )


# =====================================================
#  COMPTE
# =====================================================

def compte_par_id(compte_id):
    return _lire_un(
        "SELECT id, numero, solde, client_id FROM compte WHERE id = %s",
        (compte_id,)
    )


def compte_par_numero(numero):
    return _lire_un(
        "SELECT id, numero, solde, client_id FROM compte WHERE numero = %s",
        (numero,)
    )


def comptes_du_client(client_id):
    return _lire_tout(
        "SELECT id, numero, solde, client_id FROM compte "
        "WHERE client_id = %s ORDER BY id",
        (client_id,)
    )


def solde_compte(compte_id):
    ligne = _lire_un("SELECT solde FROM compte WHERE id = %s", (compte_id,))
    return float(ligne[0])


def historique_compte(compte_id, limite):
    return _lire_tout(
        "SELECT o.type, o.montant, o.date_op, a.code "
        "FROM operation o LEFT JOIN atm a ON a.id = o.atm_id "
        "WHERE o.compte_id = %s "
        "ORDER BY o.date_op DESC, o.id DESC LIMIT %s",
        (compte_id, limite)
    )


# =====================================================
#  OPERATIONS (chaque fonction = une transaction)
# =====================================================

def deposer(compte_id, montant, atm_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE compte SET solde = solde + %s WHERE id = %s",
            (montant, compte_id)
        )
        cursor.execute(
            "INSERT INTO operation (type, montant, compte_id, atm_id) "
            "VALUES (%s, %s, %s, %s)",
            ("depot", montant, compte_id, atm_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def retirer(compte_id, montant, atm_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE compte SET solde = solde - %s "
            "WHERE id = %s AND solde >= %s",
            (montant, compte_id, montant)
        )
        if cursor.rowcount == 0:
            conn.rollback()
            return False

        cursor.execute(
            "INSERT INTO operation (type, montant, compte_id, atm_id) "
            "VALUES (%s, %s, %s, %s)",
            ("retrait", montant, compte_id, atm_id)
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def virement(compte_id, dest_id, montant, atm_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE compte SET solde = solde - %s "
            "WHERE id = %s AND solde >= %s",
            (montant, compte_id, montant)
        )
        if cursor.rowcount == 0:
            conn.rollback()
            return False

        cursor.execute(
            "UPDATE compte SET solde = solde + %s WHERE id = %s",
            (montant, dest_id)
        )
        cursor.execute(
            "INSERT INTO operation (type, montant, compte_id, atm_id) "
            "VALUES (%s, %s, %s, %s)",
            ("virement_emis", montant, compte_id, atm_id)
        )
        cursor.execute(
            "INSERT INTO operation (type, montant, compte_id, atm_id) "
            "VALUES (%s, %s, %s, %s)",
            ("virement_recu", montant, dest_id, atm_id)
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


# =====================================================
#  ATM
# =====================================================

def atm_par_code(code):
    return _lire_un(
        "SELECT id, code, ville, adresse, statut FROM atm WHERE code = %s",
        (code,)
    )


def statistiques_atm():
    return _lire_tout(
        "SELECT a.code, a.ville, a.statut, COUNT(o.id) "
        "FROM atm a LEFT JOIN operation o ON o.atm_id = a.id "
        "GROUP BY a.id, a.code, a.ville, a.statut "
        "ORDER BY a.id"
    )


# =====================================================
#  ADMINISTRATEUR
# =====================================================

def admin_par_login(login):
    return _lire_un(
        "SELECT id, nom, login, mot_de_passe "
        "FROM administrateur WHERE login = %s",
        (login,)
    )


def creer_admin(nom, login, mot_de_passe_hache):
    _ecrire(
        "INSERT INTO administrateur (nom, login, mot_de_passe) "
        "VALUES (%s, %s, %s)",
        (nom, login, mot_de_passe_hache)
    )