#!/bin/bash
echo "🔄 SYNCHRONISATION COMPLÈTE DJANGO → MOBILE"
echo "============================================"

cd ~/garage_backend

# 1. Copie la base Django complète
echo "1️⃣  Copie de la base Django..."
cp db.sqlite3 data/garage.db

# 2. Crée la table 'clients' pour l'app mobile
echo "2️⃣  Création de la table clients..."
sqlite3 data/garage.db << 'SQL'
-- Supprimer l'ancienne table clients si elle existe
DROP TABLE IF EXISTS clients;

-- Créer la table clients avec TOUTES les données de auth_user ET garage_api_client
CREATE TABLE clients AS
SELECT 
    garage_api_client.id,
    auth_user.first_name AS prenom,
    auth_user.last_name AS nom,
    auth_user.email,
    garage_api_client.phone AS telephone,
    garage_api_client.address AS adresse,
    garage_api_client.city AS ville,
    garage_api_client.postal_code AS code_postal,
    -- Créer le login depuis le prénom.nom
    lower(auth_user.first_name || '.' || auth_user.last_name) AS login,
    '123456' AS password,
    auth_user.date_joined AS date_creation
FROM garage_api_client
LEFT JOIN auth_user ON garage_api_client.user_id = auth_user.id;
SQL

# 3. Crée la table 'vehicules' pour l'app mobile
echo "3️⃣  Création de la table vehicules..."
sqlite3 data/garage.db << 'SQL'
DROP TABLE IF EXISTS vehicules;

CREATE TABLE vehicules AS
SELECT 
    id,
    client_id,
    brand AS marque,
    model AS modele,
    license_plate AS immatriculation,
    year AS annee,
    color AS couleur,
    fuel_type AS carburant,
    mileage AS kilometrage,
    vin,
    created_at AS date_creation
FROM garage_api_vehicle;
SQL

# 4. Crée la table 'interventions' pour l'app mobile
echo "4️⃣  Création de la table interventions..."
sqlite3 data/garage.db << 'SQL'
DROP TABLE IF EXISTS interventions;

CREATE TABLE interventions AS
SELECT 
    id,
    vehicle_id AS vehicule_id,
    date AS date_intervention,
    description,
    status AS statut,
    total_cost AS prix,
    mileage AS kilometrage,
    created_at AS date_creation
FROM garage_api_intervention;
SQL

# 5. Crée la table 'rendez_vous' pour l'app mobile
echo "5️⃣  Création de la table rendez_vous..."
sqlite3 data/garage.db << 'SQL'
DROP TABLE IF EXISTS rendez_vous;

CREATE TABLE rendez_vous AS
SELECT 
    id,
    client_id,
    vehicle_id AS vehicule_id,
    appointment_date AS date_rdv,
    service_type AS type_intervention,
    description,
    status AS statut,
    created_at AS date_creation
FROM garage_api_appointment;
SQL

# 6. Crée la table 'factures' pour l'app mobile
echo "6️⃣  Création de la table factures..."
sqlite3 data/garage.db << 'SQL'
DROP TABLE IF EXISTS factures;

CREATE TABLE factures AS
SELECT 
    id,
    client_id,
    invoice_number AS numero,
    date AS date_facture,
    due_date AS date_echeance,
    total_amount AS montant_ttc,
    status AS statut_paiement,
    created_at AS date_creation
FROM garage_api_invoice;
SQL

# 7. Vérification
echo ""
echo "7️⃣  VÉRIFICATION DES DONNÉES SYNCHRONISÉES :"
echo "============================================"

echo ""
echo "📊 CLIENTS :"
sqlite3 data/garage.db "SELECT COUNT(*) FROM clients;"
echo "   Exemple :"
sqlite3 data/garage.db "SELECT id, nom, prenom, login FROM clients LIMIT 3;"

echo ""
echo "🚗 VÉHICULES :"
sqlite3 data/garage.db "SELECT COUNT(*) FROM vehicules;"
echo "   Exemple :"
sqlite3 data/garage.db "SELECT id, marque, modele, immatriculation FROM vehicules LIMIT 3;"

echo ""
echo "🔧 INTERVENTIONS :"
sqlite3 data/garage.db "SELECT COUNT(*) FROM interventions;"

echo ""
echo "📅 RENDEZ-VOUS :"
sqlite3 data/garage.db "SELECT COUNT(*) FROM rendez_vous;"

echo ""
echo "📄 FACTURES :"
sqlite3 data/garage.db "SELECT COUNT(*) FROM factures;"

echo ""
echo "✅ SYNCHRONISATION COMPLÈTE TERMINÉE !"
echo "======================================="
echo "📱 Lance l'app client : python3 run_client.py"
echo "🔑 Connecte-toi avec login = prenom.nom, password = 123456"
