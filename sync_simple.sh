#!/bin/bash
# sync_simple.sh - Synchronisation en 1 clic

echo "🔄 SYNCHRONISATION ULTRA SIMPLE"
echo "================================"

# 1. Sauvegarde automatique
cp data/garage.db sync/garage_backup_$(date +%Y%m%d_%H%M%S).db
echo "✅ Backup créé"

# 2. Demande le fichier source
echo ""
echo "📂 Où est le fichier garage.db du site web ?"
echo "   (Tape le chemin complet ou glisse-dépose le fichier)"
echo ""
read -p "Chemin: " WEB_DB

# 3. Copie
if [ -f "$WEB_DB" ]; then
    cp "$WEB_DB" data/garage.db
    echo "✅ Base mise à jour !"
    
    # 4. Met à jour les logins
    python3 scripts/fix_clients_logins.py
    
    echo ""
    echo "🎉 C'EST FINI !"
    echo "📱 Lance l'app: python3 run_client.py"
else
    echo "❌ Fichier non trouvé"
fi
