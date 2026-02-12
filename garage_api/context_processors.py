# Crée ce fichier : garage_api/context_processors.py

def user_role(request):
    """Ajoute le rôle de l'utilisateur au contexte des templates"""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.groups.filter(name='Gestionnaire').exists():
            return {'user_role': 'gestionnaire'}
        elif request.user.groups.filter(name='Client').exists():
            return {'user_role': 'client'}
    return {'user_role': None}