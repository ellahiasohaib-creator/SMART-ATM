import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="atm_db"
    )

if __name__ == "__main__":
    conn = get_connection()
    print("Connexion reussie")
    conn.close()