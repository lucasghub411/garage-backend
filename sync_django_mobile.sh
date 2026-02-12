#!/bin/bash
echo "🔄 SYNC DJANGO → MOBILE"
echo "========================"

cd ~/garage_backend

# 1. Met à jour la base Django
echo "1️⃣  Mise à jour Django..."
sqlite3 db.sqlite3 "ALTER TABLE clients ADD COLUMN login TEXT;" 2>/dev/null
sqlite3 db.sqlite3 "ALTER TABLE clients ADD COLUMN password TEXT;" 2>/dev/null
sqlite3 db.sqlite3 "UPDATE clients SET login = lower(prenom || '.' || nom), password = '123456' WHERE login IS NULL;"

# 2. Copie vers mobile
echo "2️⃣  Copie vers mobile..."
cp db.sqlite3 data/garage.db

# 3. Met à jour les logins
echo "3️⃣  Finalisation..."
python3 scripts/fix_clients_logins.py 2>/dev/null

echo ""
echo "✅ SYNC TERMINÉE !"
echo "📱 Lance: python3 run_client.py"
