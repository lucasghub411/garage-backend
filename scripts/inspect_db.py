#!/usr/bin/env python3
# inspect_db.py - Vérifie et explore la base de données

import sqlite3
import os

def main():
    print("🔍 INSPECTION DE LA BASE DE DONNÉES")
    print("=" * 50)
    
    # Vérifier si le fichier existe
    if not os.path.exists('data/garage.db'):
        print("❌ ERREUR: Le fichier 'data/garage.db' n'existe pas !")
        print("   Exécute d'abord: python3 create_tables.py")
        return
    
    # Connexion à la base
    conn = sqlite3.connect('data/garage.db')
    cursor = conn.cursor()
    
    # 1. Vérifier les tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()
    
    print(f"📋 TABLES TROUVÉES ({len(tables)}):")
    for table in tables:
        print(f"  • {table[0]}")
    
    print("\n" + "=" * 50)
    
    # 2. Vérifier le contenu de chaque table
    for table_name in [t[0] for t in tables]:
        print(f"\n📊 TABLE: {table_name.upper()}")
        print("-" * 30)
        
        # Compter les lignes
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"Nombre d'enregistrements: {count}")
        
        # Afficher les premières lignes
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            rows = cursor.fetchall()
            
            # Afficher les noms des colonnes
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            print(f"Colonnes: {', '.join(columns)}")
            
            print("\nExemples de données:")
            for i, row in enumerate(rows[:3], 1):
                print(f"  {i}. {row}")
    
    conn.close()
    
    print("\n" + "=" * 50)
    print("✅ INSPECTION TERMINÉE")
    print("\nProchaine étape: python3 database.py")

if __name__ == "__main__":
    main()
