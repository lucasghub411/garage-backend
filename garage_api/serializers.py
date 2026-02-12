from rest_framework import serializers
from .models import (
    Client, Vehicule, PieceDetachee, RendezVous,
    OrdreReparation, LigneReparation, Facture, RappelEntretien
)


class ClientSerializer(serializers.ModelSerializer):
    nom_complet = serializers.ReadOnlyField()
    nombre_vehicules = serializers.SerializerMethodField()
    
    class Meta:
        model = Client
        fields = '__all__'
    
    def get_nombre_vehicules(self, obj):
        return obj.vehicules.count()


class VehiculeSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.nom_complet', read_only=True)
    
    class Meta:
        model = Vehicule
        fields = '__all__'


class VehiculeDetailSerializer(serializers.ModelSerializer):
    client = ClientSerializer(read_only=True)
    historique_reparations = serializers.SerializerMethodField()
    
    class Meta:
        model = Vehicule
        fields = '__all__'
    
    def get_historique_reparations(self, obj):
        ordres = obj.ordres.all()[:5]  # Les 5 dernières réparations
        return OrdreReparationListSerializer(ordres, many=True).data


class PieceDetacheeSerializer(serializers.ModelSerializer):
    stock_faible = serializers.ReadOnlyField()
    marge = serializers.ReadOnlyField()
    
    class Meta:
        model = PieceDetachee
        fields = '__all__'


class RendezVousSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.nom_complet', read_only=True)
    vehicule_info = serializers.CharField(source='vehicule.__str__', read_only=True)
    
    class Meta:
        model = RendezVous
        fields = '__all__'


class LigneReparationSerializer(serializers.ModelSerializer):
    cout_main_oeuvre = serializers.ReadOnlyField()
    cout_pieces = serializers.ReadOnlyField()
    cout_total = serializers.ReadOnlyField()
    piece_nom = serializers.CharField(source='piece.nom', read_only=True)
    
    class Meta:
        model = LigneReparation
        fields = '__all__'


class OrdreReparationListSerializer(serializers.ModelSerializer):
    """Serializer pour la liste des ordres (simplifié)"""
    client_nom = serializers.CharField(source='client.nom_complet', read_only=True)
    vehicule_info = serializers.CharField(source='vehicule.__str__', read_only=True)
    cout_total = serializers.ReadOnlyField()
    
    class Meta:
        model = OrdreReparation
        fields = [
            'id', 'numero_ordre', 'client_nom', 'vehicule_info',
            'date_creation', 'statut', 'cout_total'
        ]


class OrdreReparationSerializer(serializers.ModelSerializer):
    """Serializer détaillé pour un ordre"""
    client = ClientSerializer(read_only=True)
    vehicule = VehiculeSerializer(read_only=True)
    lignes = LigneReparationSerializer(many=True, read_only=True)
    cout_total_main_oeuvre = serializers.ReadOnlyField()
    cout_total_pieces = serializers.ReadOnlyField()
    cout_total = serializers.ReadOnlyField()
    mecanicien_nom = serializers.CharField(source='mecanicien.username', read_only=True)
    
    class Meta:
        model = OrdreReparation
        fields = '__all__'


class OrdreReparationCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'un ordre"""
    
    class Meta:
        model = OrdreReparation
        fields = [
            'rendez_vous', 'client', 'vehicule', 'kilometrage_actuel',
            'description_probleme', 'diagnostic', 'observations', 'mecanicien'
        ]


class FactureSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.nom_complet', read_only=True)
    ordre_numero = serializers.CharField(source='ordre_reparation.numero_ordre', read_only=True)
    
    class Meta:
        model = Facture
        fields = '__all__'
        read_only_fields = ['numero_facture', 'date_emission', 'montant_ttc']


class RappelEntretienSerializer(serializers.ModelSerializer):
    vehicule_info = serializers.CharField(source='vehicule.__str__', read_only=True)
    client_nom = serializers.CharField(source='vehicule.client.nom_complet', read_only=True)
    
    class Meta:
        model = RappelEntretien
        fields = '__all__'


# Serializers pour les statistiques
class StatistiquesSerializer(serializers.Serializer):
    """Serializer pour les statistiques du garage"""
    total_clients = serializers.IntegerField()
    total_vehicules = serializers.IntegerField()
    total_ordres = serializers.IntegerField()
    ordres_en_cours = serializers.IntegerField()
    chiffre_affaires_mois = serializers.DecimalField(max_digits=10, decimal_places=2)
    chiffre_affaires_annee = serializers.DecimalField(max_digits=10, decimal_places=2)
    pieces_stock_faible = serializers.IntegerField()
    rendez_vous_aujourdhui = serializers.IntegerField()