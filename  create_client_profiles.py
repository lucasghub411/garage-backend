# create_client_profiles.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'votre_projet.settings')
django.setup()

from django.contrib.auth.models import User
from garage_api.models import Client

def create_missing_client_profiles():
    users_without_client = User.objects.filter(client_profile__isnull=True)
    
    for user in users_without_client:
        # Vérifier si un client avec cet email existe déjà
        existing_client = Client.objects.filter(email=user.email).first()
        
        if existing_client:
            existing_client.user = user
            existing_client.save()
            print(f"✓ Client existant lié à l'utilisateur {user.username}")
        else:
            Client.objects.create(
                user=user,
                nom=user.last_name or "Client",
                prenom=user.first_name or "Utilisateur",
                email=user.email,
                telephone="",
                adresse="",
                ville="",
                code_postal=""
            )
            print(f"✓ Profil client créé pour {user.username}")
    
    print(f"\n✅ {users_without_client.count()} profils clients créés ou mis à jour.")

if __name__ == '__main__':
    create_missing_client_profiles()