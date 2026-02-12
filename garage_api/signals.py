# garage_api/signals.py (NOUVEAU - version simple)
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

@receiver(post_save, sender=User)
def create_client_for_normal_users(sender, instance, created, **kwargs):
    """
    Crée un profil Client uniquement pour les utilisateurs non-admin
    après que la table ait été créée.
    """
    # Ne pas créer de profil pour les admins/superusers
    if instance.is_staff or instance.is_superuser:
        return
    
    # Importer ici pour éviter les imports circulaires
    from .models import Client
    
    if created:
        # Créer le client seulement si l'utilisateur vient d'être créé
        Client.objects.get_or_create(user=instance)