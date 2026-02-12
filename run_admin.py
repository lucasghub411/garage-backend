#!/usr/bin/env python3
# run_admin.py - Lanceur de l'application admin

import sys
import os

# Ajouter les dossiers au chemin Python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app_admin'))

def check_database():
    """Vérifie que la base de données existe"""
    db_path = os.path.join('data', 'garage.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Base de données manquante: {db_path}")
        print("   Essaye de la créer avec:")
        print("   python3 scripts/create_tables.py")
        
        # Vérifier si l'ancien garage.db existe
        old_db = 'garage.db'
        if os.path.exists(old_db):
            print(f"\n⚠️  Ancienne DB trouvée: {old_db}")
            response = input("Déplacer vers data/? (o/n): ")
            if response.lower() == 'o':
                import shutil
                shutil.move(old_db, db_path)
                print(f"✅ DB déplacée vers: {db_path}")
                return True
        return False
    
    print(f"✅ Base de données trouvée: {db_path}")
    return True

def main():
    print("=" * 50)
    print("🚗 GARAGE AUTOMOBILE - VERSION ADMIN")
    print("=" * 50)
    
    # Vérifier la DB
    if not check_database():
        return
    
    # Vérifier Kivy
    try:
        import kivy
        print(f"✅ Kivy {kivy.__version__} installé")
    except ImportError:
        print("❌ Kivy n'est pas installé")
        print("   Installe avec: pip install kivy")
        return
    
    # Lancer l'application
    try:
        from main import GarageApp
        print("✅ Application chargée")
        print("-" * 40)
        
        # Démarrer l'app
        GarageApp().run()
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("\nEssaie de lancer l'ancienne version:")
        print("python3 main_backup.py")

if __name__ == "__main__":
    main()
