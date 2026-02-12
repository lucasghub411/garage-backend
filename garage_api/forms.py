from django import forms
from .models import (
    Client, Vehicule, PieceDetachee, RendezVous,
    OrdreReparation, LigneReparation, Facture, RappelEntretien
)

class ClientForm(forms.ModelForm):
    """Formulaire pour créer/modifier un client"""
    class Meta:
        model = Client
        fields = ['nom', 'prenom', 'telephone', 'email', 'adresse', 'ville', 'code_postal']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+261 XX XX XXX XX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'ville': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville'}),
            'code_postal': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Code postal'}),
        }

class VehiculeForm(forms.ModelForm):
    """Formulaire pour créer/modifier un véhicule"""
    class Meta:
        model = Vehicule
        fields = [
            'client', 'marque', 'modele', 'annee', 'immatriculation',
            'numero_chassis', 'type_carburant', 'kilometrage', 'couleur',
            'date_premiere_immatriculation'
        ]
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'marque': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Toyota'}),
            'modele': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Corolla'}),
            'annee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2020'}),
            'immatriculation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'XXXX AB 000'}),
            'numero_chassis': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '17 caractères'}),
            'type_carburant': forms.Select(attrs={'class': 'form-control'}),
            'kilometrage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '50000'}),
            'couleur': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Blanc'}),
            'date_premiere_immatriculation': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

class RendezVousForm(forms.ModelForm):
    """Formulaire pour créer/modifier un rendez-vous"""
    class Meta:
        model = RendezVous
        fields = ['client', 'vehicule', 'date_heure', 'duree_estimee', 'motif', 'statut', 'notes']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'vehicule': forms.Select(attrs={'class': 'form-control'}),
            'date_heure': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'duree_estimee': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '60 minutes'}),
            'motif': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class OrdreReparationForm(forms.ModelForm):
    """Formulaire pour créer/modifier un ordre de réparation"""
    class Meta:
        model = OrdreReparation
        fields = [
            'rendez_vous', 'client', 'vehicule', 'kilometrage_actuel',
            'description_probleme', 'diagnostic', 'observations',
            'statut', 'mecanicien'
        ]
        widgets = {
            'rendez_vous': forms.Select(attrs={'class': 'form-control'}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'vehicule': forms.Select(attrs={'class': 'form-control'}),
            'kilometrage_actuel': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '50000'}),
            'description_probleme': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'diagnostic': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'mecanicien': forms.Select(attrs={'class': 'form-control'}),
        }

class LigneReparationForm(forms.ModelForm):
    """Formulaire pour ajouter une ligne de réparation"""
    class Meta:
        model = LigneReparation
        fields = [
            'description', 'heures_main_oeuvre', 'taux_horaire',
            'piece', 'quantite_piece', 'prix_piece_unitaire'
        ]
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Vidange'}),
            'heures_main_oeuvre': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'placeholder': '2.5'}),
            'taux_horaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '50.00'}),
            'piece': forms.Select(attrs={'class': 'form-control'}),
            'quantite_piece': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1'}),
            'prix_piece_unitaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '25.00'}),
        }

class PieceDetacheeForm(forms.ModelForm):
    """Formulaire pour créer/modifier une pièce détachée"""
    class Meta:
        model = PieceDetachee
        fields = [
            'reference', 'nom', 'description', 'prix_achat', 'prix_vente',
            'quantite_stock', 'seuil_alerte', 'fournisseur'
        ]
        widgets = {
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'REF-001'}),
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Filtre à huile'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prix_achat': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '10.00'}),
            'prix_vente': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '15.00'}),
            'quantite_stock': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '50'}),
            'seuil_alerte': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '5'}),
            'fournisseur': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du fournisseur'}),
        }

class FactureForm(forms.ModelForm):
    """Formulaire pour créer/modifier une facture"""
    class Meta:
        model = Facture
        fields = [
            'ordre_reparation', 'client', 'date_echeance',
            'montant_ht', 'tva', 'remise', 'statut', 'mode_paiement', 'notes'
        ]
        widgets = {
            'ordre_reparation': forms.Select(attrs={'class': 'form-control'}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'date_echeance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'montant_ht': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '100.00'}),
            'tva': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '20.00'}),
            'remise': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }