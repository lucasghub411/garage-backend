#!/usr/bin/env python3
# run_client.py - Lanceur de l'application client

import sys
import os

def main():
    print("=" * 50)
    print("👤 GARAGE AUTOMOBILE - PORTAL CLIENT")
    print("=" * 50)
    
    # Vérifier la DB
    db_path = os.path.join('data', 'garage.db')
    if not os.path.exists(db_path):
        print(f"❌ Base non trouvée: {db_path}")
        print("   Exécute d'abord: python3 scripts/upgrade_db_for_clients.py")
        return
    
    print(f"✅ Base trouvée: {db_path}")
    
    # Vérifier Kivy
    try:
        import kivy
        print(f"✅ Kivy {kivy.__version__} installé")
    except ImportError:
        print("❌ Kivy non installé")
        print("   Installe avec: pip install kivy")
        return
    
    # Ajouter les chemins Python
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app_client'))
    
    # Lancer l'app
    try:
        print("🚀 Chargement de l'application client...")
        from app_client.main import ClientApp
        print("✅ Application chargée")
        print("-" * 40)
        ClientApp().run()
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        print("\nCrée d'abord le fichier app_client/main.py")
        print("Prochaine étape: Crée app_client/main.py")

if __name__ == "__main__":
    main()
