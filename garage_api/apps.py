# garage_api/apps.py
from django.apps import AppConfig

class GarageApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'garage_api'
    verbose_name = 'Gestion Garage'
    
    def ready(self):
        # Import des signaux (seulement après migrations)
        try:
            import garage_api.signals
        except Exception as e:
            # Ignorer si les tables n'existent pas encore
            pass