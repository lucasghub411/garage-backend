#!/usr/bin/env python3
# sync_simple.py - Synchronisation manuelle simple

import os
import shutil
import sys
from datetime import datetime

def print_menu():
    print("=" * 50)
    print("🔄 SYNCHRONISATION GARAGE.DB")
    print("=" * 50)
    print("\nQue veux-tu faire ?")
    print("1. 📥 IMPORTER depuis le site web (web → mobile)")
    print("2. 📤 EXPORTER vers le site web (mobile → web)")
    print("3. 🔍 Vérifier l'état actuel")
    print("4. ❌ Quitter")
    print("-" * 50)

def import_from_web():
    """Copie la DB du web vers le mobile"""
    print("\n📥 IMPORT depuis le site web")
    print("-" * 30)
    
    # Demander le chemin du fichier web
    web_db = input("Chemin du fichier garage.db du site web:\n> ").strip()
    
    if not os.path.exists(web_db):
        print(f"❌ Fichier non trouvé: {web_db}")
        return
    
    # Chemin de la DB mobile
    mobile_db = "data/garage.db"
    
    # Backup de l'ancienne DB
    if os.path.exists(mobile_db):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"data/garage_backup_{timestamp}.db"
        shutil.copy2(mobile_db, backup_path)
        print(f"✅ Backup créé: {backup_path}")
    
    # Copier la nouvelle DB
    shutil.copy2(web_db, mobile_db)
    
    print(f"✅ DB importée: {web_db} → {mobile_db}")
    
    # Vérifier
    file_size = os.path.getsize(mobile_db)
    print(f"📊 Taille: {file_size} octets")
    
    # Exécuter les mises à jour si besoin
    print("\n🔧 Mise à jour de la structure...")
    os.system("python3 scripts/upgrade_db_for_clients.py")
    os.system("python3 scripts/fix_clients_logins.py")

def export_to_web():
    """Copie la DB du mobile vers le web"""
    print("\n📤 EXPORT vers le site web")
    print("-" * 30)
    
    mobile_db = "data/garage.db"
    
    if not os.path.exists(mobile_db):
        print(f"❌ Fichier mobile non trouvé: {mobile_db}")
        return
    
    # Demander où sauvegarder
    print("Où veux-tu sauvegarder la DB pour le site web ?")
    print("1. Dans le dossier courant (garage_backend/)")
    print("2. Autre chemin")
    
    choice = input("> ").strip()
    
    if choice == "1":
        dest_path = "garage_for_web.db"
    else:
        dest_path = input("Chemin complet:\n> ").strip()
    
    # Copier
    shutil.copy2(mobile_db, dest_path)
    
    print(f"✅ DB exportée: {mobile_db} → {dest_path}")
    print(f"\n⚠️  PENSE À:")
    print(f"1. Upload {dest_path} sur ton site web")
    print(f"2. Remplace l'ancien garage.db")
    print(f"3. Vérifie que tout fonctionne")

def check_status():
    """Vérifie l'état actuel"""
    print("\n🔍 ÉTAT ACTUEL")
    print("-" * 30)
    
    mobile_db = "data/garage.db"
    
    if os.path.exists(mobile_db):
        size = os.path.getsize(mobile_db)
        mod_time = datetime.fromtimestamp(os.path.getmtime(mobile_db))
        
        print(f"📱 DB MOBILE: {mobile_db}")
        print(f"   📊 Taille: {size} octets")
        print(f"   🕐 Dernière modif: {mod_time}")
        
        # Compter les clients
        import sqlite3
        try:
            conn = sqlite3.connect(mobile_db)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM clients")
            nb_clients = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM clients WHERE login IS NOT NULL")
            nb_with_login = cursor.fetchone()[0]
            
            print(f"   👥 Clients: {nb_clients} (dont {nb_with_login} avec login)")
            
            conn.close()
        except:
            print("   ⚠️  Impossible de lire la DB")
    else:
        print(f"❌ DB mobile non trouvée: {mobile_db}")
    
    print(f"\n💡 Pour synchroniser:")
    print(f"   python3 scripts/sync_simple.py")

def main():
    while True:
        print_menu()
        choice = input("\nTon choix (1-4): ").strip()
        
        if choice == "1":
            import_from_web()
        elif choice == "2":
            export_to_web()
        elif choice == "3":
            check_status()
        elif choice == "4":
            print("\n👋 À bientôt !")
            break
        else:
            print("❌ Choix invalide")
        
        input("\n↵ Appuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    main()
