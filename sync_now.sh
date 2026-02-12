#!/bin/bash
cd ~/garage_backend
echo "🔄 Synchronisation Django → Mobile"
cp db.sqlite3 data/garage.db
echo "✅ Base copiée !"
echo "📱 Lance l'app : python3 run_client.py"
