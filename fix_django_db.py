import sqlite3

print("🔧 CORRECTION DE LA BASE DJANGO")
print("=" * 50)

# Connexion à la base Django
conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

# 1. Vérifier les colonnes existantes
cursor.execute("PRAGMA table_info(clients)")
columns = [col[1] for col in cursor.fetchall()]
print(f"📋 Colonnes existantes: {columns}")

# 2. Ajouter login si manquant
if 'login' not in columns:
    print("➕ Ajout de la colonne 'login'...")
    cursor.execute("ALTER TABLE clients ADD COLUMN login TEXT")
    
    # Trouver le nom de la colonne pour le prénom/nom
    prenom_col = 'prenom' if 'prenom' in columns else 'first_name'
    nom_col = 'nom' if 'nom' in columns else 'last_name'
    
    # Générer les logins
    cursor.execute(f'''
        UPDATE clients 
        SET login = lower(COALESCE({prenom_col}, '') || '.' || COALESCE({nom_col}, ''))
        WHERE login IS NULL
    ''')
    print(f"   ✅ Logins générés avec {prenom_col}.{nom_col}")

# 3. Ajouter password si manquant
if 'password' not in columns:
    print("➕ Ajout de la colonne 'password'...")
    cursor.execute("ALTER TABLE clients ADD COLUMN password TEXT")
    cursor.execute("UPDATE clients SET password = '123456' WHERE password IS NULL")
    print("   ✅ Mot de passe par défaut '123456'")

# 4. Vérifier les utilisateurs sans login
cursor.execute("SELECT COUNT(*) FROM clients WHERE login IS NULL")
count = cursor.fetchone()[0]
if count > 0:
    print(f"⚠️  {count} clients sans login - correction...")
    cursor.execute(f'''
        UPDATE clients 
        SET login = 'client' || id 
        WHERE login IS NULL
    ''')

# 5. Afficher quelques clients
print("\n📝 Exemples de clients:")
cursor.execute("SELECT id, nom, prenom, login, password FROM clients LIMIT 5")
for row in cursor.fetchall():
    print(f"   • ID {row[0]}: {row[2]} {row[1]} -> login: {row[3]}, pwd: {row[4]}")

conn.commit()
conn.close()

print("\n✅ Base Django corrigée !")
print("📱 Copie vers l'app mobile...")

# Copier vers l'app mobile
import shutil
shutil.copy2('db.sqlite3', 'data/garage.db')
print("✅ Synchronisation mobile terminée !")
print("\n🎯 Connecte-toi avec:")
print("   • Login: prenom.nom (ex: jean.dupont)")
print("   • Mot de passe: 123456")
