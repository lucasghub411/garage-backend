#!/bin/bash
echo "🔄 SYNC DJANGO → MOBILE (ULTIME)"
echo "================================"

cd ~/garage_backend

# 1. Ajoute les colonnes login/password à garage_api_client
echo "1️⃣  Ajout des colonnes login/password..."
sqlite3 db.sqlite3 "ALTER TABLE garage_api_client ADD COLUMN login TEXT;" 2>/dev/null
sqlite3 db.sqlite3 "ALTER TABLE garage_api_client ADD COLUMN password TEXT;" 2>/dev/null

# 2. Met à jour les logins en prenant les infos de auth_user
echo "2️⃣  Génération des logins depuis auth_user..."
sqlite3 db.sqlite3 << 'SQL'
UPDATE garage_api_client 
SET 
    login = (
        SELECT lower(first_name || '.' || last_name) 
        FROM auth_user 
        WHERE auth_user.id = garage_api_client.user_id
    ),
    password = '123456'
WHERE login IS NULL;
SQL

# 3. Copie vers la base mobile
echo "3️⃣  Copie vers l'app mobile..."
cp db.sqlite3 data/garage.db

# 4. Crée la table 'clients' pour l'app mobile
echo "4️⃣  Création de la table clients..."
sqlite3 data/garage.db << 'SQL'
DROP TABLE IF EXISTS clients;

CREATE TABLE clients AS
SELECT 
    garage_api_client.id,
    auth_user.first_name AS prenom,
    auth_user.last_name AS nom,
    auth_user.email,
    garage_api_client.phone AS telephone,
    garage_api_client.login,
    garage_api_client.password,
    garage_api_client.user_id
FROM garage_api_client
LEFT JOIN auth_user ON garage_api_client.user_id = auth_user.id;
SQL

# 5. Vérification
echo ""
echo "5️⃣  Vérification des clients créés :"
echo "----------------------------------------"
sqlite3 data/garage.db "SELECT id, prenom, nom, login, password FROM clients LIMIT 10;"

echo ""
echo "✅ SYNCHRONISATION TERMINÉE AVEC SUCCÈS !"
echo "========================================="
echo "📱 Lance l'app client : python3 run_client.py"
echo "🔑 Mot de passe par défaut : 123456"
echo ""
