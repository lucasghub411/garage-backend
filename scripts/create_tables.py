#!/usr/bin/env python3
# create_tables.py - Crée la structure de la base de données

import sqlite3
import os

def main():
    print("🔧 Création de la base de données 'data/garage.db'...")
    
    # Supprime l'ancien fichier s'il existe
    if os.path.exists('data/garage.db'):
        os.remove('data/garage.db')
        print("⚠️  Ancien fichier garage.db supprimé")
    
    try:
        # Connexion à la base de données
        conn = sqlite3.connect('data/garage.db')
        cursor = conn.cursor()
        
        # 1. Table CLIENTS
        cursor.execute('''
            CREATE TABLE clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                prenom TEXT NOT NULL,
                telephone TEXT,
                email TEXT,
                adresse TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("✅ Table 'clients' créée")
        
        # 2. Table VÉHICULES
        cursor.execute('''
            CREATE TABLE vehicules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                marque TEXT NOT NULL,
                modele TEXT NOT NULL,
                immatriculation TEXT UNIQUE,
                annee INTEGER,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        ''')
        print("✅ Table 'vehicules' créée")
        
        # 3. Table INTERVENTIONS
        cursor.execute('''
            CREATE TABLE interventions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicule_id INTEGER NOT NULL,
                date DATE NOT NULL,
                description TEXT NOT NULL,
                prix REAL DEFAULT 0,
                statut TEXT DEFAULT 'en_cours',
                FOREIGN KEY (vehicule_id) REFERENCES vehicules(id)
            )
        ''')
        print("✅ Table 'interventions' créée")
        
        # Ajout de données de test
        print("\n📝 Ajout de données de test...")
        
        # Clients
        cursor.execute("INSERT INTO clients (nom, prenom, telephone) VALUES ('Dupont', 'Jean', '01 23 45 67 89')")
        cursor.execute("INSERT INTO clients (nom, prenom, telephone) VALUES ('Martin', 'Marie', '06 12 34 56 78')")
        print("✅ 2 clients ajoutés")
        
        # Véhicules
        cursor.execute("INSERT INTO vehicules (client_id, marque, modele, immatriculation) VALUES (1, 'Renault', 'Clio', 'AB-123-CD')")
        cursor.execute("INSERT INTO vehicules (client_id, marque, modele, immatriculation) VALUES (2, 'Peugeot', '308', 'EF-456-GH')")
        print("✅ 2 véhicules ajoutés")
        
        # Interventions
        cursor.execute("INSERT INTO interventions (vehicule_id, date, description, prix) VALUES (1, '2024-01-15', 'Vidange complète', 120.50)")
        cursor.execute("INSERT INTO interventions (vehicule_id, date, description, statut) VALUES (2, '2024-02-20', 'Révision générale', 'planifiée')")
        print("✅ 2 interventions ajoutées")
        
        # Sauvegarde
        conn.commit()
        
        # Vérification
        print("\n📊 VÉRIFICATION DES DONNÉES :")
        print("-" * 40)
        
        cursor.execute("SELECT COUNT(*) FROM clients")
        print(f"Clients: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM vehicules")
        print(f"Véhicules: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM interventions")
        print(f"Interventions: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT c.nom, c.prenom, v.marque, v.modele FROM clients c JOIN vehicules v ON c.id = v.client_id")
        print("\n🔗 Clients avec leurs véhicules :")
        for row in cursor.fetchall():
            print(f"  • {row[0]} {row[1]} → {row[2]} {row[3]}")
        
        conn.close()
        
        # Vérifier la taille du fichier
        file_size = os.path.getsize('data/garage.db')
        print(f"\n💾 Fichier créé: 'data/garage.db' ({file_size} octets)")
        print("✅ BASE DE DONNÉES CRÉÉE AVEC SUCCÈS !")
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")

if __name__ == "__main__":
    main()
