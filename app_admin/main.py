#!/usr/bin/env python3
# main.py - Interface mobile Kivy pour le garage - VERSION CORRIGÉE

import kivy
kivy.require('2.3.0')

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput

# Importer notre module de base de données
from core.database import GarageDB

# Configuration de la fenêtre (taille mobile)
Window.size = (360, 640)

# ==================== ÉCRAN D'ACCUEIL ====================

class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Titre
        title = Label(
            text='GARAGE AUTOMOBILE',
            font_size='28sp',
            bold=True,
            size_hint_y=0.2,
            color=(0.1, 0.4, 0.8, 1)
        )
        layout.add_widget(title)
        
        # Récupérer les statistiques
        self.db = GarageDB()
        stats = self.db.get_stats()
        
        stats_label = Label(
            text=f"Clients: {stats['clients']} | Véhicules: {stats['vehicules']}",
            font_size='16sp',
            size_hint_y=0.1
        )
        layout.add_widget(stats_label)
        
        # Boutons principaux
        buttons_layout = BoxLayout(orientation='vertical', spacing=10)
        
        # Bouton Clients
        btn_clients = Button(
            text='👥 GÉRER LES CLIENTS',
            size_hint_y=0.15,
            background_color=(0.2, 0.6, 0.8, 1),
            font_size='18sp'
        )
        btn_clients.bind(on_press=self.go_to_clients)
        buttons_layout.add_widget(btn_clients)
        
        # Bouton Véhicules
        btn_vehicules = Button(
            text='🚗 GÉRER LES VÉHICULES',
            size_hint_y=0.15,
            background_color=(0.3, 0.7, 0.5, 1),
            font_size='18sp'
        )
        btn_vehicules.bind(on_press=self.go_to_vehicules)
        buttons_layout.add_widget(btn_vehicules)
        
        # Bouton Interventions
        btn_interventions = Button(
            text='🔧 GÉRER LES INTERVENTIONS',
            size_hint_y=0.15,
            background_color=(0.9, 0.5, 0.2, 1),
            font_size='18sp'
        )
        btn_interventions.bind(on_press=self.go_to_interventions)
        buttons_layout.add_widget(btn_interventions)
        
        # Bouton Quitter
        btn_quit = Button(
            text='❌ QUITTER',
            size_hint_y=0.1,
            background_color=(0.8, 0.2, 0.2, 1),
            font_size='18sp'
        )
        btn_quit.bind(on_press=self.quit_app)
        buttons_layout.add_widget(btn_quit)
        
        layout.add_widget(buttons_layout)
        self.add_widget(layout)
    
    def go_to_clients(self, instance):
        self.manager.current = 'clients'
    
    def go_to_vehicules(self, instance):
        self.manager.current = 'vehicules'
    
    def go_to_interventions(self, instance):
        self.manager.current = 'interventions'
    
    def quit_app(self, instance):
        App.get_running_app().stop()

# ==================== ÉCRAN CLIENTS ====================

class ClientsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = GarageDB()
        self.build_ui()
    
    def build_ui(self):
        layout = BoxLayout(orientation='vertical')
        
        # En-tête
        header = BoxLayout(size_hint_y=0.15, padding=5)
        
        btn_back = Button(text='←', size_hint_x=0.2)
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        title = Label(text='👥 CLIENTS', font_size='22sp', bold=True)
        header.add_widget(title)
        
        btn_add = Button(text='+', size_hint_x=0.2)
        btn_add.bind(on_press=self.show_add_client_popup)
        header.add_widget(btn_add)
        
        layout.add_widget(header)
        
        # Liste des clients
        self.scroll = ScrollView()
        self.clients_grid = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.clients_grid.bind(minimum_height=self.clients_grid.setter('height'))
        
        self.scroll.add_widget(self.clients_grid)
        layout.add_widget(self.scroll)
        
        self.add_widget(layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'
    
    def on_enter(self):
        """Chargé quand on arrive sur cet écran"""
        self.load_clients()
    
    def load_clients(self):
        """Charge la liste des clients"""
        self.clients_grid.clear_widgets()
        
        clients = self.db.get_all_clients()
        
        if not clients:
            label = Label(
                text='Aucun client',
                font_size='18sp',
                size_hint_y=None,
                height=100
            )
            self.clients_grid.add_widget(label)
            return
        
        for client in clients:
            # Créer un bouton pour chaque client
            btn = Button(
                text=f"{client['nom']} {client['prenom']}\n📞 {client['telephone'] or ''}",
                font_size='16sp',
                size_hint_y=None,
                height=100,
                background_color=(0.9, 0.9, 0.9, 1),
                halign='left',
                valign='middle'
            )
            btn.bind(on_press=lambda instance, c=client: self.show_client_details(c))
            self.clients_grid.add_widget(btn)
    
    def show_add_client_popup(self, instance):
        """Affiche le popup pour ajouter un client"""
        content = BoxLayout(orientation='vertical', padding=20, spacing=10)
        
        content.add_widget(Label(text='NOUVEAU CLIENT', font_size='20sp', bold=True))
        
        # Champs de saisie
        self.nom_input = TextInput(hint_text='Nom', multiline=False)
        self.prenom_input = TextInput(hint_text='Prénom', multiline=False)
        self.telephone_input = TextInput(hint_text='Téléphone', multiline=False)
        
        content.add_widget(self.nom_input)
        content.add_widget(self.prenom_input)
        content.add_widget(self.telephone_input)
        
        # Boutons
        btn_layout = BoxLayout(size_hint_y=0.3, spacing=10)
        
        btn_cancel = Button(text='ANNULER')
        btn_cancel.bind(on_press=self.close_popup)
        
        btn_save = Button(text='ENREGISTRER', background_color=(0, 0.7, 0, 1))
        btn_save.bind(on_press=self.save_new_client)
        
        btn_layout.add_widget(btn_cancel)
        btn_layout.add_widget(btn_save)
        
        content.add_widget(btn_layout)
        
        self.popup = Popup(title='', content=content, size_hint=(0.9, 0.5))
        self.popup.open()
    
    def close_popup(self, instance):
        if hasattr(self, 'popup'):
            self.popup.dismiss()
    
    def save_new_client(self, instance):
        """Sauvegarde le nouveau client"""
        nom = self.nom_input.text.strip()
        prenom = self.prenom_input.text.strip()
        telephone = self.telephone_input.text.strip()
        
        if not nom or not prenom:
            self.show_message('Erreur', 'Le nom et le prénom sont obligatoires')
            return
        
        try:
            client_id = self.db.add_client(nom, prenom, telephone)
            self.show_message('Succès', f'Client ajouté ! (ID: {client_id})')
            self.popup.dismiss()
            self.load_clients()  # Recharge la liste
        except Exception as e:
            self.show_message('Erreur', f'Erreur: {str(e)}')
    
    def show_client_details(self, client):
        """Affiche les détails d'un client"""
        content = BoxLayout(orientation='vertical', padding=20, spacing=10)
        
        details = f"""
        {client['nom']} {client['prenom']}
        
        📞 {client['telephone'] or 'Pas de téléphone'}
        📧 {client['email'] or 'Pas d\'email'}
        
        Inscrit le: {client['date_creation']}
        """
        
        label = Label(text=details, font_size='16sp', halign='left')
        label.bind(size=label.setter('text_size'))
        
        scroll = ScrollView()
        scroll.add_widget(label)
        content.add_widget(scroll)
        
        btn_close = Button(text='FERMER', size_hint_y=0.3)
        btn_close.bind(on_press=lambda x: popup.dismiss())
        content.add_widget(btn_close)
        
        popup = Popup(title='Détails du client', content=content, size_hint=(0.8, 0.5))
        popup.open()
    
    def show_message(self, title, message):
        """Affiche un message popup"""
        content = BoxLayout(orientation='vertical', padding=10)
        content.add_widget(Label(text=message))
        
        btn = Button(text='OK', size_hint_y=0.3)
        btn.bind(on_press=lambda x: popup.dismiss())
        content.add_widget(btn)
        
        popup = Popup(title=title, content=content, size_hint=(0.7, 0.4))
        popup.open()

# ==================== ÉCRAN VÉHICULES ====================

class VehiculesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical')
        
        # En-tête
        header = BoxLayout(size_hint_y=0.15)
        btn_back = Button(text='←', size_hint_x=0.2)
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        header.add_widget(Label(text='🚗 VÉHICULES', font_size='22sp', bold=True))
        layout.add_widget(header)
        
        # Message
        message = BoxLayout(orientation='vertical', padding=20)
        message.add_widget(Label(
            text='Fonctionnalité en développement',
            font_size='20sp'
        ))
        message.add_widget(Label(
            text='\nÀ venir prochainement:\n• Liste des véhicules\n• Ajout de véhicule\n• Recherche par immatriculation',
            font_size='16sp'
        ))
        layout.add_widget(message)
        
        self.add_widget(layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'

# ==================== ÉCRAN INTERVENTIONS ====================

class InterventionsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        layout = BoxLayout(orientation='vertical')
        
        # En-tête
        header = BoxLayout(size_hint_y=0.15)
        btn_back = Button(text='←', size_hint_x=0.2)
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        header.add_widget(Label(text='🔧 INTERVENTIONS', font_size='22sp', bold=True))
        layout.add_widget(header)
        
        # Message
        message = BoxLayout(orientation='vertical', padding=20)
        message.add_widget(Label(
            text='Fonctionnalité en développement',
            font_size='20sp'
        ))
        message.add_widget(Label(
            text='\nÀ venir prochainement:\n• Liste des interventions\n• Nouvelle intervention\n• Suivi des réparations',
            font_size='16sp'
        ))
        layout.add_widget(message)
        
        self.add_widget(layout)
    
    def go_back(self, instance):
        self.manager.current = 'home'

# ==================== APPLICATION PRINCIPALE ====================

class GarageApp(App):
    def build(self):
        # Créer le gestionnaire d'écrans
        sm = ScreenManager()
        
        # Ajouter les écrans
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(ClientsScreen(name='clients'))
        sm.add_widget(VehiculesScreen(name='vehicules'))
        sm.add_widget(InterventionsScreen(name='interventions'))
        
        return sm

# ==================== POINT D'ENTRÉE ====================

if __name__ == '__main__':
    print("🚀 Lancement de l'application Garage Mobile...")
    print("📱 Interface: Kivy 2.3.1")
    print("💾 Base de données: SQLite3")
    print("-" * 40)
    
    GarageApp().run()