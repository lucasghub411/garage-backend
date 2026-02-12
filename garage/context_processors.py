# garage/context_processors.py
def user_groups(request):
    """
    Ajoute les informations sur les groupes de l'utilisateur au contexte
    """
    context = {}
    
    if request.user.is_authenticated:
        context['is_admin'] = request.user.is_staff
        context['is_client'] = not request.user.is_staff
        context['user_groups'] = list(request.user.groups.values_list('name', flat=True))
    
    return context