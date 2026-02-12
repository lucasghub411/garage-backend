#!/usr/bin/env python3
# upgrade_db_for_clients.py - Ajoute les tables pour les clients

import sqlite3
import os

def upgrade_database():
    db_path = 'data/garage.db'
    
    if not os.path.exists(db_path):
        print(f"❌ Base non trouvée: {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=" * 50)
    print("🔧 MISE À JOUR DE LA BASE POUR LES CLIENTS")
    print("=" * 50)
    
    # 1. Ajouter login et mot de passe aux clients
    print("\n1. Ajout login/mot de passe...")
    try:
        cursor.execute("ALTER TABLE clients ADD COLUMN login TEXT")
        cursor.execute("ALTER TABLE clients ADD COLUMN password TEXT")
        print("   ✅ Colonnes ajoutées")
    except sqlite3.OperationalError:
        print("   ⚠️  Colonnes déjà existantes")
    
    # 2. Table des rendez-vous
    print("\n2. Création table rendez-vous...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rendez_vous (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            vehicule_id INTEGER NOT NULL,
            date_rdv DATETIME NOT NULL,
            type_intervention TEXT,
            description TEXT,
            statut TEXT DEFAULT 'demande',
            FOREIGN KEY (client_id) REFERENCES clients(id),
            FOREIGN KEY (vehicule_id) REFERENCES vehicules(id)
        )
    ''')
    print("   ✅ Table 'rendez_vous' créée")
    
    # 3. Table des factures (version client)
    print("\n3. Création table factures...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS factures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT UNIQUE NOT NULL,
            client_id INTEGER NOT NULL,
            montant_ttc REAL NOT NULL,
            date_facture DATE NOT NULL,
            statut_paiement TEXT DEFAULT 'impayée',
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    ''')
    print("   ✅ Table 'factures' créée")
    
    # 4. Donner des logins aux clients existants
    print("\n4. Attribution des logins aux clients...")
    cursor.execute("SELECT id, nom, prenom FROM clients")
    clients = cursor.fetchall()
    
    for client_id, nom, prenom in clients:
        login = f"{prenom.lower()}.{nom.lower()}"
        password = "123456"  # Mot de passe par défaut
        
        cursor.execute('''
            UPDATE clients 
            SET login = ?, password = ?
            WHERE id = ?
        ''', (login, password, client_id))
    
    print(f"   ✅ {len(clients)} clients mis à jour")
    print("   📋 Logins attribués:")
    for client_id, nom, prenom in clients:
        print(f"      • {prenom} {nom}: {prenom.lower()}.{nom.lower()}")
    
    # 5. Ajouter des données de test
    print("\n5. Ajout des données de test...")
    
    # Rendez-vous de test
    cursor.execute('''
        INSERT OR IGNORE INTO rendez_vous 
        (client_id, vehicule_id, date_rdv, type_intervention, statut)
        VALUES 
        (1, 1, '2024-03-15 09:00:00', 'vidange', 'confirmé'),
        (2, 2, '2024-03-20 14:30:00', 'révision', 'demande')
    ''')
    print("   ✅ 2 rendez-vous ajoutés")
    
    # Factures de test
    cursor.execute('''
        INSERT OR IGNORE INTO factures 
        (numero, client_id, montant_ttc, date_facture, statut_paiement)
        VALUES 
        ('FACT-2024-001', 1, 144.60, '2024-01-20', 'payée'),
        ('FACT-2024-002', 2, 420.00, '2024-02-15', 'impayée')
    ''')
    print("   ✅ 2 factures ajoutées")
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 50)
    print("✅ BASE DE DONNÉES MISE À JOUR AVEC SUCCÈS !")
    print("=" * 50)
    print("\n📋 RÉCAPITULATIF:")
    print("   • Login/mot de passe pour chaque client")
    print("   • Table des rendez-vous")
    print("   • Table des factures")
    print("   • Données de test ajoutées")
    print("\n�� LOGINS DE TEST (mot de passe: 123456):")
    print("   • jean.dupont")
    print("   • marie.martin")
    print("   • paul.durand")
    print("\n➡️  Prochaine étape: python3 run_client.py")
    
    return True

if __name__ == "__main__":
    upgrade_database()
