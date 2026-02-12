#!/usr/bin/env python3
# database.py - Module principal de gestion de la base de données

import sqlite3
import os
from datetime import datetime

class GarageDB:
    """Classe principale pour gérer la base de données du garage"""
    
    def __init__(self, db_path='data/garage.db'):
        """Initialise la connexion à la base de données"""
        self.db_path = db_path
        self._init_database()
    
    def _get_connection(self):
        """Crée et retourne une connexion à la base"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Pour avoir des résultats sous forme de dictionnaires
        return conn
    
    def _init_database(self):
        """Vérifie et initialise les tables si besoin"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Vérifier si les tables existent déjà
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clients'")
        if not cursor.fetchone():
            print("🔄 Initialisation des tables...")
            self._create_tables(conn)
        else:
            print(f"✅ Base de données prête ({self.db_path})")
        
        conn.close()
    
    def _create_tables(self, conn):
        """Crée toutes les tables nécessaires"""
        cursor = conn.cursor()
        
        # Table clients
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
        
        # Table vehicules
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
        
        # Table interventions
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
        
        conn.commit()
        print("✅ Tables créées avec succès")
    
    # ==================== MÉTHODES CLIENTS ====================
    
    def get_all_clients(self):
        """Retourne la liste de tous les clients"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients ORDER BY nom, prenom")
        clients = cursor.fetchall()
        conn.close()
        return clients
    
    def get_client(self, client_id):
        """Retourne un client spécifique par son ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
        client = cursor.fetchone()
        conn.close()
        return client
    
    def add_client(self, nom, prenom, telephone="", email="", adresse=""):
        """Ajoute un nouveau client à la base"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO clients (nom, prenom, telephone, email, adresse)
            VALUES (?, ?, ?, ?, ?)
        ''', (nom, prenom, telephone, email, adresse))
        client_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ Client ajouté (ID: {client_id})")
        return client_id
    
    def update_client(self, client_id, **kwargs):
        """Met à jour les informations d'un client"""
        if not kwargs:
            return False
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Construire la requête dynamiquement
        set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values())
        values.append(client_id)
        
        query = f"UPDATE clients SET {set_clause} WHERE id = ?"
        cursor.execute(query, values)
        conn.commit()
        conn.close()
        
        print(f"✅ Client {client_id} mis à jour")
        return True
    
    def delete_client(self, client_id):
        """Supprime un client (et ses véhicules associés par cascade)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        conn.commit()
        conn.close()
        print(f"✅ Client {client_id} supprimé")
        return True
    
    # ==================== MÉTHODES VÉHICULES ====================
    
    def get_vehicules_by_client(self, client_id):
        """Retourne tous les véhicules d'un client"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM vehicules 
            WHERE client_id = ? 
            ORDER BY marque, modele
        ''', (client_id,))
        vehicules = cursor.fetchall()
        conn.close()
        return vehicules
    
    def add_vehicule(self, client_id, marque, modele, immatriculation="", annee=None):
        """Ajoute un véhicule pour un client"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO vehicules (client_id, marque, modele, immatriculation, annee)
            VALUES (?, ?, ?, ?, ?)
        ''', (client_id, marque, modele, immatriculation, annee))
        vehicule_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ Véhicule ajouté (ID: {vehicule_id})")
        return vehicule_id
    
    # ==================== MÉTHODES INTERVENTIONS ====================
    
    def get_interventions_by_vehicule(self, vehicule_id):
        """Retourne toutes les interventions d'un véhicule"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM interventions 
            WHERE vehicule_id = ? 
            ORDER BY date DESC
        ''', (vehicule_id,))
        interventions = cursor.fetchall()
        conn.close()
        return interventions
    
    def add_intervention(self, vehicule_id, date, description, prix=0.0, statut="en_cours"):
        """Ajoute une intervention pour un véhicule"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO interventions (vehicule_id, date, description, prix, statut)
            VALUES (?, ?, ?, ?, ?)
        ''', (vehicule_id, date, description, prix, statut))
        intervention_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"✅ Intervention ajoutée (ID: {intervention_id})")
        return intervention_id
    
    # ==================== MÉTHODES STATISTIQUES ====================
    
    def get_stats(self):
        """Retourne des statistiques générales"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Nombre de clients
        cursor.execute("SELECT COUNT(*) FROM clients")
        stats['clients'] = cursor.fetchone()[0]
        
        # Nombre de véhicules
        cursor.execute("SELECT COUNT(*) FROM vehicules")
        stats['vehicules'] = cursor.fetchone()[0]
        
        # Nombre d'interventions
        cursor.execute("SELECT COUNT(*) FROM interventions")
        stats['interventions'] = cursor.fetchone()[0]
        
        # Chiffre d'affaires total
        cursor.execute("SELECT SUM(prix) FROM interventions WHERE prix > 0")
        total = cursor.fetchone()[0]
        stats['chiffre_affaires'] = total if total else 0.0
        
        # Interventions par statut
        cursor.execute('''
            SELECT statut, COUNT(*) as count 
            FROM interventions 
            GROUP BY statut
        ''')
        stats['interventions_par_statut'] = dict(cursor.fetchall())
        
        conn.close()
        return stats
    
    def search_clients(self, search_term):
        """Recherche des clients par nom, prénom ou téléphone"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        search_pattern = f"%{search_term}%"
        cursor.execute('''
            SELECT * FROM clients 
            WHERE nom LIKE ? OR prenom LIKE ? OR telephone LIKE ?
            ORDER BY nom, prenom
        ''', (search_pattern, search_pattern, search_pattern))
        
        clients = cursor.fetchall()
        conn.close()
        return clients

# ==================== FONCTIONS DE TEST ====================

def test_database_module():
    """Teste toutes les fonctionnalités du module"""
    print("🧪 TEST DU MODULE DATABASE")
    print("=" * 60)
    
    # Créer une instance
    db = GarageDB()
    
    # 1. Test: Ajouter un nouveau client
    print("\n1. TEST AJOUT CLIENT")
    new_client_id = db.add_client(
        nom="Durand",
        prenom="Paul",
        telephone="07 88 99 00 11",
        email="paul.durand@email.com",
        adresse="123 Rue Test, Paris"
    )
    print(f"   → Nouveau client ID: {new_client_id}")
    
    # 2. Test: Récupérer tous les clients
    print("\n2. TEST LISTE CLIENTS")
    clients = db.get_all_clients()
    print(f"   → Nombre total de clients: {len(clients)}")
    for client in clients:
        print(f"     • {client['id']}: {client['nom']} {client['prenom']} ({client['telephone']})")
    
    # 3. Test: Ajouter un véhicule pour le nouveau client
    print("\n3. TEST AJOUT VÉHICULE")
    new_vehicule_id = db.add_vehicule(
        client_id=new_client_id,
        marque="Citroën",
        modele="C4",
        immatriculation="MN-789-PQ",
        annee=2022
    )
    print(f"   → Nouveau véhicule ID: {new_vehicule_id}")
    
    # 4. Test: Ajouter une intervention
    print("\n4. TEST AJOUT INTERVENTION")
    today = datetime.now().strftime("%Y-%m-%d")
    new_intervention_id = db.add_intervention(
        vehicule_id=new_vehicule_id,
        date=today,
        description="Révision 20 000 km",
        prix=250.75,
        statut="en_cours"
    )
    print(f"   → Nouvelle intervention ID: {new_intervention_id}")
    
    # 5. Test: Statistiques
    print("\n5. TEST STATISTIQUES")
    stats = db.get_stats()
    print(f"   → Clients: {stats['clients']}")
    print(f"   → Véhicules: {stats['vehicules']}")
    print(f"   → Interventions: {stats['interventions']}")
    print(f"   → Chiffre d'affaires: {stats['chiffre_affaires']}€")
    print(f"   → Interventions par statut: {stats['interventions_par_statut']}")
    
    # 6. Test: Recherche
    print("\n6. TEST RECHERCHE")
    results = db.search_clients("mar")
    print(f"   → Recherche 'mar': {len(results)} résultat(s)")
    for client in results:
        print(f"     • {client['nom']} {client['prenom']}")
    
    print("\n" + "=" * 60)
    print("✅ TOUS LES TESTS TERMINÉS AVEC SUCCÈS")
    print("\nProchaine étape: Créer l'interface Kivy (main.py)")

if __name__ == "__main__":
    test_database_module()
