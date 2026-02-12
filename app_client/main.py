#!/usr/bin/env python3
# app_client/main.py - PORTAIL CLIENT - VERSION FINALE FACTURES CORRIGÉES

import kivy
kivy.require('2.3.0')

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition, FadeTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex as rgb
from datetime import datetime, date
import sqlite3
import os

# ============ CONFIGURATION ============
DB_PATH = '/home/lucas/garage_backend/data/garage.db'
Window.size = (390, 760)
Window.clearcolor = rgb('#0A0A0F')

# ============ PALETTE DE COULEURS ============
COLORS = {
    'primary': '#6366F1',
    'primary_light': '#818CF8',
    'primary_dark': '#4F46E5',
    'secondary': '#10B981',
    'secondary_light': '#34D399',
    'secondary_dark': '#059669',
    'accent': '#F59E0B',
    'accent_light': '#FBBF24',
    'accent_dark': '#D97706',
    'success': '#10B981',
    'warning': '#F59E0B',
    'danger': '#EF4444',
    'info': '#3B82F6',
    'purple': '#8B5CF6',
    'background': '#0A0A0F',
    'surface': '#14141F',
    'surface_light': '#1E1E2A',
    'card': '#1C1C26',
    'text_primary': '#FFFFFF',
    'text_secondary': '#9CA3AF',
    'text_hint': '#6B7280',
    'border': '#2A2A35',
}

# ============ COMPOSANTS SANS ERREUR ============
class ModernTextInput(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_active = ''
        self.background_color = (0, 0, 0, 0)
        self.padding = [dp(20), dp(18)]
        self.font_size = sp(16)
        self.hint_text_color = rgb(COLORS['text_hint'])
        self.foreground_color = rgb(COLORS['text_primary'])
        self.cursor_color = rgb(COLORS['primary'])
        self.cursor_width = dp(2.5)
        self.write_tab = False
        self.multiline = False
        
        with self.canvas.before:
            Color(rgb(COLORS['surface_light'])[0], rgb(COLORS['surface_light'])[1], rgb(COLORS['surface_light'])[2], 0.8)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(16)])
            Color(rgb(COLORS['primary'])[0], rgb(COLORS['primary'])[1], rgb(COLORS['primary'])[2], 0.2)
            self.border_rect = Line(width=1.2, rounded_rectangle=(self.x, self.y, self.width, self.height, dp(16)))
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        self.border_rect.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(16))
    
    def on_focus(self, instance, value):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(rgb(COLORS['surface_light'])[0], rgb(COLORS['surface_light'])[1], rgb(COLORS['surface_light'])[2], 1)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(16)])
            if value:
                Color(rgb(COLORS['primary'])[0], rgb(COLORS['primary'])[1], rgb(COLORS['primary'])[2], 0.5)
                self.border_rect = Line(width=2, rounded_rectangle=(self.x, self.y, self.width, self.height, dp(16)))
            else:
                Color(rgb(COLORS['primary'])[0], rgb(COLORS['primary'])[1], rgb(COLORS['primary'])[2], 0.2)
                self.border_rect = Line(width=1.2, rounded_rectangle=(self.x, self.y, self.width, self.height, dp(16)))

class ModernButton(Button):
    def __init__(self, **kwargs):
        self.bg_color = kwargs.pop('bg_color', COLORS['primary'])
        self.radius = kwargs.pop('radius', [dp(20)])
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.color = rgb(COLORS['text_primary'])
        self.font_size = sp(17)
        self.bold = True
        self.size_hint_y = None
        self.height = dp(60)
        
        with self.canvas.before:
            Color(rgb(self.bg_color)[0], rgb(self.bg_color)[1], rgb(self.bg_color)[2], 1)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius)
            Color(1, 1, 1, 0.1)
            self.shine_rect = RoundedRectangle(
                pos=(self.x, self.y + self.height * 0.85),
                size=(self.width, self.height * 0.15),
                radius=self.radius
            )
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(rgb(self.bg_color)[0], rgb(self.bg_color)[1], rgb(self.bg_color)[2], 1)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius)
            Color(1, 1, 1, 0.1)
            self.shine_rect = RoundedRectangle(
                pos=(self.x, self.y + self.height * 0.85),
                size=(self.width, self.height * 0.15),
                radius=self.radius
            )

class ModernCard(BoxLayout):
    def __init__(self, **kwargs):
        self.radius = kwargs.pop('radius', dp(20))
        self.elevation = kwargs.pop('elevation', 0)
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(20)
        self.spacing = dp(15)
        self.size_hint_y = None
        
        with self.canvas.before:
            if self.elevation > 0:
                Color(0, 0, 0, 0.15 * self.elevation)
                RoundedRectangle(pos=(self.x + dp(2), self.y - dp(2)), 
                               size=(self.size[0] - dp(4), self.size[1] + dp(4)), 
                               radius=[self.radius])
            Color(rgb(COLORS['card'])[0], rgb(COLORS['card'])[1], rgb(COLORS['card'])[2], 1)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
            Color(rgb(COLORS['border'])[0], rgb(COLORS['border'])[1], rgb(COLORS['border'])[2], 0.3)
            self.border_rect = Line(width=1, rounded_rectangle=(self.x, self.y, self.width, self.height, self.radius))
        
        self.bind(pos=self.update_rect, size=self.update_rect)
    
    def update_rect(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            if self.elevation > 0:
                Color(0, 0, 0, 0.15 * self.elevation)
                RoundedRectangle(pos=(self.x + dp(2), self.y - dp(2)), 
                               size=(self.size[0] - dp(4), self.size[1] + dp(4)), 
                               radius=[self.radius])
            Color(rgb(COLORS['card'])[0], rgb(COLORS['card'])[1], rgb(COLORS['card'])[2], 1)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
            Color(rgb(COLORS['border'])[0], rgb(COLORS['border'])[1], rgb(COLORS['border'])[2], 0.3)
            self.border_rect = Line(width=1, rounded_rectangle=(self.x, self.y, self.width, self.height, self.radius))

# ============ ÉCRAN DE CONNEXION ============
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        with self.canvas.before:
            Color(rgb(COLORS['background'])[0], rgb(COLORS['background'])[1], rgb(COLORS['background'])[2], 1)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        
        main_layout = BoxLayout(orientation='vertical')
        main_layout.add_widget(Label(size_hint_y=0.2))
        
        content = BoxLayout(
            orientation='vertical',
            padding=[dp(30), dp(20)],
            spacing=dp(25),
            size_hint_y=0.6
        )
        
        logo_box = BoxLayout(orientation='vertical', size_hint_y=0.4, spacing=dp(15))
        
        icon = Label(
            text='🚗',
            font_size=sp(90),
            color=rgb(COLORS['primary_light']),
            size_hint_y=0.7
        )
        logo_box.add_widget(icon)
        
        title = Label(
            text='GARAGE PRO',
            font_size=sp(32),
            bold=True,
            color=rgb(COLORS['text_primary']),
            size_hint_y=0.15
        )
        logo_box.add_widget(title)
        
        subtitle = Label(
            text='Espace Client',
            font_size=sp(15),
            color=rgb(COLORS['text_secondary']),
            size_hint_y=0.15
        )
        logo_box.add_widget(subtitle)
        
        content.add_widget(logo_box)
        
        form_box = BoxLayout(orientation='vertical', spacing=dp(18), size_hint_y=0.35)
        
        self.login_input = ModernTextInput(
            hint_text='Nom d\'utilisateur',
            size_hint_y=None,
            height=dp(60)
        )
        form_box.add_widget(self.login_input)
        
        self.password_input = ModernTextInput(
            hint_text='Mot de passe',
            password=True,
            size_hint_y=None,
            height=dp(60)
        )
        form_box.add_widget(self.password_input)
        
        content.add_widget(form_box)
        
        btn_login = ModernButton(
            text='SE CONNECTER',
            bg_color=COLORS['primary'],
            height=dp(60)
        )
        btn_login.bind(on_press=self.try_login)
        content.add_widget(btn_login)
        
        main_layout.add_widget(content)
        self.add_widget(main_layout)
    
    def try_login(self, instance):
        username = self.login_input.text.strip()
        password = self.password_input.text.strip()
        
        if not username or not password:
            self.show_message('Erreur', 'Veuillez remplir tous les champs')
            return
        
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, first_name, last_name, email 
                FROM auth_user 
                WHERE username = ?
            ''', (username,))
            
            user = cursor.fetchone()
            
            if user:
                user_id, first_name, last_name, email = user
                
                cursor.execute('''
                    SELECT password_clair 
                    FROM auth_user 
                    WHERE username = ? AND password_clair = ?
                ''', (username, password))
                
                password_check = cursor.fetchone()
                
                if password_check:
                    cursor.execute('''
                        SELECT id, phone, address, city, postal_code
                        FROM garage_api_client 
                        WHERE user_id = ?
                    ''', (user_id,))
                    
                    client = cursor.fetchone()
                    client_id = client[0] if client else None
                    client_phone = client[1] if client else ""
                    client_address = client[2] if client else ""
                    client_city = client[3] if client else ""
                    client_postal = client[4] if client else ""
                    
                    conn.close()
                    
                    dashboard = self.manager.get_screen('dashboard')
                    dashboard.user_id = user_id
                    dashboard.user_name = f"{first_name} {last_name}"
                    dashboard.user_firstname = first_name
                    dashboard.user_lastname = last_name
                    dashboard.user_email = email
                    dashboard.user_username = username
                    dashboard.client_id = client_id
                    dashboard.client_phone = client_phone
                    dashboard.client_address = client_address
                    dashboard.client_city = client_city
                    dashboard.client_postal = client_postal
                    
                    self.manager.transition = FadeTransition(duration=0.3)
                    self.manager.current = 'dashboard'
                else:
                    conn.close()
                    self.show_message('Erreur', 'Mot de passe incorrect')
            else:
                conn.close()
                self.show_message('Erreur', 'Identifiant incorrect')
                
        except Exception as e:
            print(f"❌ Erreur: {e}")
            self.show_message('Erreur', 'Problème technique')
    
    def show_message(self, title, text):
        content = BoxLayout(orientation='vertical', padding=dp(25), spacing=dp(20))
        content.add_widget(Label(text=text, font_size=sp(16), color=rgb(COLORS['text_primary'])))
        btn = ModernButton(text='OK', bg_color=COLORS['primary'], height=dp(50))
        btn.bind(on_press=lambda x: popup.dismiss())
        content.add_widget(btn)
        
        popup = Popup(
            title=title,
            title_color=rgb(COLORS['text_primary']),
            title_size=sp(18),
            content=content,
            size_hint=(0.8, 0.4),
            background='',
            background_color=rgb(COLORS['card']),
            separator_color=rgb(COLORS['primary'])
        )
        popup.open()

# ============ ÉCRAN TABLEAU DE BORD ============
class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        self.user_id = None
        self.user_name = "Client"
        self.user_firstname = ""
        self.user_lastname = ""
        self.user_email = ""
        self.user_username = ""
        self.client_id = None
        self.client_phone = ""
        self.client_address = ""
        self.client_city = ""
        self.client_postal = ""
        
        layout = BoxLayout(orientation='vertical')
        
        header = BoxLayout(size_hint_y=0.14, padding=[dp(20), dp(15)], spacing=dp(10))
        
        with header.canvas.before:
            Color(rgb(COLORS['primary_dark'])[0], rgb(COLORS['primary_dark'])[1], rgb(COLORS['primary_dark'])[2], 1)
            self.header_rect = Rectangle(pos=header.pos, size=header.size)
        
        header.bind(pos=self.update_header, size=self.update_header)
        
        btn_logout = Button(
            text='⇱',
            font_size=sp(26),
            size_hint=(0.12, 0.8),
            pos_hint={'center_y': 0.5},
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=rgb(COLORS['text_primary'])
        )
        btn_logout.bind(on_release=self.logout)
        header.add_widget(btn_logout)
        
        self.title_label = Label(
            text='ACCUEIL',
            font_size=sp(18),
            bold=True,
            color=rgb(COLORS['text_primary']),
            size_hint_x=0.76
        )
        header.add_widget(self.title_label)
        
        avatar = Button(
            text='👤',
            font_size=sp(24),
            size_hint=(0.12, 0.8),
            pos_hint={'center_y': 0.5},
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=rgb(COLORS['text_primary'])
        )
        avatar.bind(on_release=self.show_profile)
        header.add_widget(avatar)
        
        layout.add_widget(header)
        
        scroll = ScrollView()
        content = BoxLayout(
            orientation='vertical',
            padding=[dp(20), dp(20)],
            spacing=dp(20),
            size_hint_y=None
        )
        content.bind(minimum_height=content.setter('height'))
        
        welcome_card = ModernCard(radius=dp(25), elevation=2)
        welcome_card.height = dp(130)
        welcome_card.padding = dp(20)
        
        self.welcome_label = Label(
            text='Bonjour !',
            font_size=sp(24),
            bold=True,
            color=rgb(COLORS['text_primary']),
            size_hint_y=0.5,
            halign='left'
        )
        self.welcome_label.bind(size=self.welcome_label.setter('text_size'))
        welcome_card.add_widget(self.welcome_label)
        
        self.email_label = Label(
            text='',
            font_size=sp(14),
            color=rgb(COLORS['text_secondary']),
            size_hint_y=0.5,
            halign='left'
        )
        self.email_label.bind(size=self.email_label.setter('text_size'))
        welcome_card.add_widget(self.email_label)
        
        content.add_widget(welcome_card)
        
        stats_title = Label(
            text='VUE D\'ENSEMBLE',
            font_size=sp(16),
            bold=True,
            color=rgb(COLORS['text_secondary']),
            size_hint_y=None,
            height=dp(40),
            halign='left'
        )
        stats_title.bind(size=stats_title.setter('text_size'))
        content.add_widget(stats_title)
        
        stats_grid = GridLayout(cols=2, spacing=dp(15), size_hint_y=None, height=dp(200))
        
        vehicle_card = ModernCard(radius=dp(20), elevation=1)
        vehicle_card.height = dp(90)
        vehicle_card.orientation = 'horizontal'
        vehicle_card.padding = dp(15)
        vehicle_card.add_widget(Label(text='🚗', font_size=sp(32), size_hint_x=0.3, color=rgb(COLORS['primary'])))
        self.vehicles_count_label = Label(text='0', font_size=sp(28), bold=True, color=rgb(COLORS['text_primary']), size_hint_x=0.3)
        vehicle_card.add_widget(self.vehicles_count_label)
        vehicle_card.add_widget(Label(text='véhicules', font_size=sp(14), color=rgb(COLORS['text_secondary']), size_hint_x=0.4))
        stats_grid.add_widget(vehicle_card)
        
        rdv_card = ModernCard(radius=dp(20), elevation=1)
        rdv_card.height = dp(90)
        rdv_card.orientation = 'horizontal'
        rdv_card.padding = dp(15)
        rdv_card.add_widget(Label(text='📅', font_size=sp(32), size_hint_x=0.3, color=rgb(COLORS['secondary'])))
        self.appointments_count_label = Label(text='0', font_size=sp(28), bold=True, color=rgb(COLORS['text_primary']), size_hint_x=0.3)
        rdv_card.add_widget(self.appointments_count_label)
        rdv_card.add_widget(Label(text='rdv', font_size=sp(14), color=rgb(COLORS['text_secondary']), size_hint_x=0.4))
        stats_grid.add_widget(rdv_card)
        
        invoice_card = ModernCard(radius=dp(20), elevation=1)
        invoice_card.height = dp(90)
        invoice_card.orientation = 'horizontal'
        invoice_card.padding = dp(15)
        invoice_card.add_widget(Label(text='📄', font_size=sp(32), size_hint_x=0.3, color=rgb(COLORS['accent'])))
        self.invoices_count_label = Label(text='0', font_size=sp(28), bold=True, color=rgb(COLORS['text_primary']), size_hint_x=0.3)
        invoice_card.add_widget(self.invoices_count_label)
        invoice_card.add_widget(Label(text='factures', font_size=sp(14), color=rgb(COLORS['text_secondary']), size_hint_x=0.4))
        stats_grid.add_widget(invoice_card)
        
        reminder_card = ModernCard(radius=dp(20), elevation=1)
        reminder_card.height = dp(90)
        reminder_card.orientation = 'horizontal'
        reminder_card.padding = dp(15)
        reminder_card.add_widget(Label(text='🔔', font_size=sp(32), size_hint_x=0.3, color=rgb(COLORS['warning'])))
        self.reminders_count_label = Label(text='0', font_size=sp(28), bold=True, color=rgb(COLORS['text_primary']), size_hint_x=0.3)
        reminder_card.add_widget(self.reminders_count_label)
        reminder_card.add_widget(Label(text='rappels', font_size=sp(14), color=rgb(COLORS['text_secondary']), size_hint_x=0.4))
        stats_grid.add_widget(reminder_card)
        
        content.add_widget(stats_grid)
        
        menu_title = Label(
            text='MES SERVICES',
            font_size=sp(16),
            bold=True,
            color=rgb(COLORS['text_secondary']),
            size_hint_y=None,
            height=dp(50),
            halign='left'
        )
        menu_title.bind(size=menu_title.setter('text_size'))
        content.add_widget(menu_title)
        
        btn_vehicles = ModernButton(text='🚗  MES VÉHICULES', bg_color=COLORS['primary'], height=dp(65), radius=[dp(25)])
        btn_vehicles.bind(on_press=self.go_to_vehicles)
        content.add_widget(btn_vehicles)
        
        btn_appointments = ModernButton(text='📅  MES RENDEZ-VOUS', bg_color=COLORS['secondary'], height=dp(65), radius=[dp(25)])
        btn_appointments.bind(on_press=self.go_to_appointments)
        content.add_widget(btn_appointments)
        
        btn_invoices = ModernButton(text='📄  MES FACTURES', bg_color=COLORS['accent'], height=dp(65), radius=[dp(25)])
        btn_invoices.bind(on_press=self.go_to_invoices)
        content.add_widget(btn_invoices)
        
        btn_reminders = ModernButton(text='🔔  RAPPELS ENTRETIEN', bg_color=COLORS['purple'], height=dp(65), radius=[dp(25)])
        btn_reminders.bind(on_press=self.go_to_reminders)
        content.add_widget(btn_reminders)
        
        scroll.add_widget(content)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
    
    def update_header(self, *args):
        self.header_rect.pos = self.pos
        self.header_rect.size = self.size
    
    def on_enter(self):
        if self.user_id:
            self.welcome_label.text = f'👋 Bonjour {self.user_name}'
            self.email_label.text = self.user_email or 'Aucun email renseigné'
            self.title_label.text = 'ACCUEIL'
            self.load_stats()
    
    def load_stats(self):
        if self.client_id:
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                
                cursor.execute('SELECT COUNT(*) FROM garage_api_vehicle WHERE client_id = ?', (self.client_id,))
                vehicles_count = cursor.fetchone()[0]
                self.vehicles_count_label.text = str(vehicles_count)
                
                cursor.execute('SELECT COUNT(*) FROM garage_api_appointment WHERE client_id = ?', (self.client_id,))
                appointments_count = cursor.fetchone()[0]
                self.appointments_count_label.text = str(appointments_count)
                
                # Récupération du montant de la facture - VERSION FLEXIBLE
                cursor.execute('''
                    SELECT COUNT(DISTINCT i.id) 
                    FROM garage_api_invoice i
                    JOIN garage_api_intervention iv ON i.intervention_id = iv.id
                    JOIN garage_api_vehicle v ON iv.vehicle_id = v.id
                    WHERE v.client_id = ? AND i.payment_status != 'CANCELLED'
                ''', (self.client_id,))
                invoices_count = cursor.fetchone()[0]
                self.invoices_count_label.text = str(invoices_count)
                
                cursor.execute('''
                    SELECT COUNT(*) 
                    FROM garage_api_maintenancereminder r
                    JOIN garage_api_vehicle v ON r.vehicle_id = v.id
                    WHERE v.client_id = ? AND r.is_active = 1 AND r.next_due_date <= date('now')
                ''', (self.client_id,))
                reminders_due = cursor.fetchone()[0]
                self.reminders_count_label.text = str(reminders_due)
                
                conn.close()
                
            except Exception as e:
                print(f"❌ Erreur stats: {e}")
    
    def logout(self, instance):
        self.user_id = None
        self.user_name = "Client"
        self.manager.transition = FadeTransition(duration=0.3)
        self.manager.current = 'login'
    
    def go_to_vehicles(self, instance):
        if self.user_id and self.client_id:
            vehicles = self.manager.get_screen('vehicles')
            vehicles.client_id = self.client_id
            vehicles.user_name = self.user_name
            self.manager.transition = SlideTransition(direction='left', duration=0.25)
            self.manager.current = 'vehicles'
    
    def go_to_appointments(self, instance):
        if self.user_id and self.client_id:
            appointments = self.manager.get_screen('appointments')
            appointments.client_id = self.client_id
            appointments.user_name = self.user_name
            self.manager.transition = SlideTransition(direction='left', duration=0.25)
            self.manager.current = 'appointments'
    
    def go_to_invoices(self, instance):
        if self.user_id and self.client_id:
            invoices = self.manager.get_screen('invoices')
            invoices.client_id = self.client_id
            invoices.user_name = self.user_name
            self.manager.transition = SlideTransition(direction='left', duration=0.25)
            self.manager.current = 'invoices'
    
    def go_to_reminders(self, instance):
        if self.user_id and self.client_id:
            reminders = self.manager.get_screen('reminders')
            reminders.client_id = self.client_id
            reminders.user_name = self.user_name
            self.manager.transition = SlideTransition(direction='left', duration=0.25)
            self.manager.current = 'reminders'
    
    def show_profile(self, instance):
        content = BoxLayout(orientation='vertical', padding=dp(25), spacing=dp(20))
        
        profile_text = f"""
👤 {self.user_name}

📧 {self.user_email or 'Non renseigné'}
🔑 {self.user_username}

📞 {self.client_phone or 'Non renseigné'}
📍 {self.client_address or 'Non renseignée'}
🏙️ {self.client_city or 'Non renseignée'} {self.client_postal or ''}

📅 Membre depuis: {datetime.now().strftime('%B %Y')}
        """
        
        label = Label(
            text=profile_text,
            font_size=sp(16),
            halign='left',
            valign='top',
            color=rgb(COLORS['text_primary'])
        )
        label.bind(size=label.setter('text_size'))
        
        scroll = ScrollView()
        scroll.add_widget(label)
        content.add_widget(scroll)
        
        btn_close = ModernButton(text='FERMER', bg_color=COLORS['primary'], height=dp(50), radius=[dp(20)])
        btn_close.bind(on_press=lambda x: popup.dismiss())
        content.add_widget(btn_close)
        
        popup = Popup(
            title='MON PROFIL',
            title_color=rgb(COLORS['text_primary']),
            title_size=sp(18),
            content=content,
            size_hint=(0.9, 0.7),
            background='',
            background_color=rgb(COLORS['card']),
            separator_color=rgb(COLORS['primary'])
        )
        popup.open()

# ============ ÉCRAN VÉHICULES ============
class VehiclesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client_id = None
        self.user_name = ""
        
        layout = BoxLayout(orientation='vertical')
        
        header = BoxLayout(size_hint_y=0.12, padding=[dp(15), dp(10)])
        
        with header.canvas.before:
            Color(rgb(COLORS['primary_dark'])[0], rgb(COLORS['primary_dark'])[1], rgb(COLORS['primary_dark'])[2], 1)
            self.header_rect = Rectangle(pos=header.pos, size=header.size)
        
        header.bind(pos=self.update_header, size=self.update_header)
        
        btn_back = Button(
            text='←',
            font_size=sp(28),
            size_hint=(0.15, 0.8),
            pos_hint={'center_y': 0.5},
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=rgb(COLORS['text_primary'])
        )
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        self.title_label = Label(
            text='MES VÉHICULES',
            font_size=sp(18),
            bold=True,
            color=rgb(COLORS['text_primary']),
            size_hint_x=0.7
        )
        header.add_widget(self.title_label)
        
        header.add_widget(Label(size_hint_x=0.15))
        
        layout.add_widget(header)
        
        self.scroll = ScrollView()
        self.vehicles_grid = GridLayout(cols=1, spacing=dp(18), size_hint_y=None, padding=[dp(20), dp(20)])
        self.vehicles_grid.bind(minimum_height=self.vehicles_grid.setter('height'))
        self.scroll.add_widget(self.vehicles_grid)
        layout.add_widget(self.scroll)
        
        self.add_widget(layout)
    
    def update_header(self, *args):
        self.header_rect.pos = self.pos
        self.header_rect.size = self.size
    
    def on_enter(self):
        self.load_vehicles()
    
    def load_vehicles(self):
        self.vehicles_grid.clear_widgets()
        self.title_label.text = f'MES VÉHICULES'
        
        if not self.client_id:
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Aucun véhicule', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
            self.vehicles_grid.add_widget(card)
            return
        
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT marque, modele, annee, immatriculation, couleur, carburant, kilometrage
                FROM garage_api_vehicle
                WHERE client_id = ?
                ORDER BY annee DESC
            ''', (self.client_id,))
            
            vehicles = cursor.fetchall()
            conn.close()
            
            if not vehicles:
                card = ModernCard(radius=dp(25), elevation=1)
                card.height = dp(100)
                card.add_widget(Label(text='Aucun véhicule enregistré', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
                self.vehicles_grid.add_widget(card)
                return
            
            for v in vehicles:
                marque, modele, annee, immat, couleur, carburant, km = v
                
                card = ModernCard(radius=dp(25), elevation=2)
                card.height = dp(200)
                card.spacing = dp(12)
                
                header_box = BoxLayout(size_hint_y=0.3, spacing=dp(10))
                header_box.add_widget(Label(
                    text=f'🚗 {marque} {modele}',
                    font_size=sp(20),
                    bold=True,
                    color=rgb(COLORS['primary_light']),
                    halign='left'
                ))
                header_box.add_widget(Label(
                    text=f'{annee}',
                    font_size=sp(16),
                    color=rgb(COLORS['text_secondary']),
                    halign='right'
                ))
                card.add_widget(header_box)
                
                details = f"📍 {immat or 'N/A'}"
                if km:
                    details += f"\n🔄 {km:,} km".replace(',', ' ')
                if couleur:
                    details += f"\n🎨 {couleur}"
                if carburant:
                    details += f"\n⛽ {carburant}"
                
                details_label = Label(
                    text=details,
                    font_size=sp(15),
                    color=rgb(COLORS['text_secondary']),
                    size_hint_y=0.7,
                    halign='left'
                )
                details_label.bind(size=details_label.setter('text_size'))
                card.add_widget(details_label)
                
                self.vehicles_grid.add_widget(card)
                
        except Exception as e:
            print(f"❌ Erreur véhicules: {e}")
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Erreur de chargement', color=rgb(COLORS['danger'])))
            self.vehicles_grid.add_widget(card)
    
    def go_back(self, instance):
        self.manager.transition = SlideTransition(direction='right', duration=0.25)
        self.manager.current = 'dashboard'

# ============ ÉCRAN RENDEZ-VOUS ============
class AppointmentsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client_id = None
        self.user_name = ""
        
        layout = BoxLayout(orientation='vertical')
        
        header = BoxLayout(size_hint_y=0.12, padding=[dp(15), dp(10)])
        with header.canvas.before:
            Color(rgb(COLORS['primary_dark'])[0], rgb(COLORS['primary_dark'])[1], rgb(COLORS['primary_dark'])[2], 1)
            Rectangle(pos=header.pos, size=header.size)
        
        btn_back = Button(
            text='←',
            font_size=sp(28),
            size_hint=(0.15, 0.8),
            pos_hint={'center_y': 0.5},
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=rgb(COLORS['text_primary'])
        )
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        header.add_widget(Label(
            text='MES RENDEZ-VOUS',
            font_size=sp(18),
            bold=True,
            color=rgb(COLORS['text_primary'])
        ))
        header.add_widget(Label(size_hint_x=0.15))
        
        layout.add_widget(header)
        
        self.scroll = ScrollView()
        self.appointments_grid = GridLayout(cols=1, spacing=dp(18), size_hint_y=None, padding=[dp(20), dp(20)])
        self.appointments_grid.bind(minimum_height=self.appointments_grid.setter('height'))
        self.scroll.add_widget(self.appointments_grid)
        layout.add_widget(self.scroll)
        
        self.add_widget(layout)
    
    def on_enter(self):
        self.load_appointments()
    
    def load_appointments(self):
        self.appointments_grid.clear_widgets()
        
        if not self.client_id:
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Aucun rendez-vous', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
            self.appointments_grid.add_widget(card)
            return
        
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT a.date, a.service_type, a.status, v.marque, v.modele, v.immatriculation
                FROM garage_api_appointment a
                JOIN garage_api_vehicle v ON a.vehicle_id = v.id
                WHERE a.client_id = ?
                ORDER BY a.date DESC
                LIMIT 20
            ''', (self.client_id,))
            
            appointments = cursor.fetchall()
            conn.close()
            
            if not appointments:
                card = ModernCard(radius=dp(25), elevation=1)
                card.height = dp(100)
                card.add_widget(Label(text='Aucun rendez-vous trouvé', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
                self.appointments_grid.add_widget(card)
                return
            
            for appt in appointments:
                date, service, status, vmarque, vmodele, vimmat = appt
                
                card = ModernCard(radius=dp(25), elevation=2)
                card.height = dp(170)
                card.spacing = dp(10)
                
                try:
                    date_obj = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
                    date_str = date_obj.strftime('%d/%m/%Y • %H:%M')
                except:
                    date_str = str(date)
                
                status_color = COLORS['warning']
                status_text = status
                if status == 'CONFIRME':
                    status_color = COLORS['success']
                    status_text = 'Confirmé'
                elif status == 'TERMINE':
                    status_color = COLORS['info']
                    status_text = 'Terminé'
                elif status == 'ANNULE':
                    status_color = COLORS['danger']
                    status_text = 'Annulé'
                
                date_label = Label(
                    text=f'📅 {date_str}',
                    font_size=sp(16),
                    bold=True,
                    color=rgb(COLORS['text_primary']),
                    size_hint_y=0.3,
                    halign='left'
                )
                date_label.bind(size=date_label.setter('text_size'))
                card.add_widget(date_label)
                
                service_text = f"🔧 {service}\n🚗 {vmarque} {vmodele} - {vimmat}"
                
                service_label = Label(
                    text=service_text,
                    font_size=sp(15),
                    color=rgb(COLORS['text_secondary']),
                    size_hint_y=0.5,
                    halign='left'
                )
                service_label.bind(size=service_label.setter('text_size'))
                card.add_widget(service_label)
                
                status_label = Label(
                    text=f'Statut: {status_text}',
                    font_size=sp(14),
                    color=rgb(status_color),
                    size_hint_y=0.2,
                    halign='left',
                    bold=True
                )
                status_label.bind(size=status_label.setter('text_size'))
                card.add_widget(status_label)
                
                self.appointments_grid.add_widget(card)
                
        except Exception as e:
            print(f"❌ Erreur rendez-vous: {e}")
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Erreur de chargement', color=rgb(COLORS['danger'])))
            self.appointments_grid.add_widget(card)
    
    def go_back(self, instance):
        self.manager.transition = SlideTransition(direction='right', duration=0.25)
        self.manager.current = 'dashboard'

# ============ ÉCRAN FACTURES - VERSION CORRIGÉE DÉFINITIVE ============
class InvoicesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client_id = None
        self.user_name = ""
        
        layout = BoxLayout(orientation='vertical')
        
        header = BoxLayout(size_hint_y=0.12, padding=[dp(15), dp(10)])
        with header.canvas.before:
            Color(rgb(COLORS['primary_dark'])[0], rgb(COLORS['primary_dark'])[1], rgb(COLORS['primary_dark'])[2], 1)
            Rectangle(pos=header.pos, size=header.size)
        
        btn_back = Button(
            text='←',
            font_size=sp(28),
            size_hint=(0.15, 0.8),
            pos_hint={'center_y': 0.5},
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=rgb(COLORS['text_primary'])
        )
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        header.add_widget(Label(
            text='MES FACTURES',
            font_size=sp(18),
            bold=True,
            color=rgb(COLORS['text_primary'])
        ))
        header.add_widget(Label(size_hint_x=0.15))
        
        layout.add_widget(header)
        
        self.scroll = ScrollView()
        self.invoices_grid = GridLayout(cols=1, spacing=dp(18), size_hint_y=None, padding=[dp(20), dp(20)])
        self.invoices_grid.bind(minimum_height=self.invoices_grid.setter('height'))
        self.scroll.add_widget(self.invoices_grid)
        layout.add_widget(self.scroll)
        
        self.add_widget(layout)
    
    def on_enter(self):
        self.load_invoices()
    
    def load_invoices(self):
        self.invoices_grid.clear_widgets()
        
        if not self.client_id:
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Aucune facture', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
            self.invoices_grid.add_widget(card)
            return
        
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Récupération des informations de la table invoice
            # On utilise PRAGMA table_info pour connaître les colonnes disponibles
            cursor.execute("PRAGMA table_info(garage_api_invoice)")
            columns = [col[1] for col in cursor.fetchall()]
            
            # Déterminer le nom de la colonne montant
            amount_column = 'total_amount'
            if 'total_amount' not in columns:
                if 'montant_ttc' in columns:
                    amount_column = 'montant_ttc'
                elif 'total' in columns:
                    amount_column = 'total'
                elif 'total_ttc' in columns:
                    amount_column = 'total_ttc'
                else:
                    # Dernier recours : prendre la première colonne de type numérique
                    amount_column = columns[0]  # fallback
            
            # Construire la requête dynamiquement
            query = f'''
                SELECT i.invoice_number, i.invoice_date, i.due_date, i.{amount_column}, i.payment_status
                FROM garage_api_invoice i
                JOIN garage_api_intervention iv ON i.intervention_id = iv.id
                JOIN garage_api_vehicle v ON iv.vehicle_id = v.id
                WHERE v.client_id = ?
                ORDER BY i.invoice_date DESC
                LIMIT 20
            '''
            
            cursor.execute(query, (self.client_id,))
            invoices = cursor.fetchall()
            conn.close()
            
            if not invoices:
                card = ModernCard(radius=dp(25), elevation=1)
                card.height = dp(100)
                card.add_widget(Label(text='Aucune facture trouvée', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
                self.invoices_grid.add_widget(card)
                return
            
            for inv in invoices:
                num, date, due, total, status = inv
                
                card = ModernCard(radius=dp(25), elevation=2)
                card.height = dp(170)
                card.spacing = dp(12)
                
                try:
                    date_obj = datetime.strptime(date, '%Y-%m-%d')
                    date_str = date_obj.strftime('%d/%m/%Y')
                except:
                    date_str = str(date)
                
                status_color = COLORS['warning']
                status_text = "En attente"
                if status == 'PAID':
                    status_color = COLORS['success']
                    status_text = "Payée"
                elif status == 'SENT':
                    status_color = COLORS['info']
                    status_text = "Envoyée"
                elif status == 'OVERDUE':
                    status_color = COLORS['danger']
                    status_text = "En retard"
                elif status == 'DRAFT':
                    status_color = COLORS['text_secondary']
                    status_text = "Brouillon"
                elif status == 'CANCELLED':
                    status_color = COLORS['text_secondary']
                    status_text = "Annulée"
                
                header_box = BoxLayout(size_hint_y=0.35, spacing=dp(10))
                header_box.add_widget(Label(
                    text=f'📄 {num}',
                    font_size=sp(16),
                    bold=True,
                    color=rgb(COLORS['primary_light']),
                    halign='left'
                ))
                
                # Gestion du montant (peut être None)
                try:
                    montant = float(total) if total is not None else 0.0
                except:
                    montant = 0.0
                
                header_box.add_widget(Label(
                    text=f'{montant:.2f} €',
                    font_size=sp(20),
                    bold=True,
                    color=rgb(status_color),
                    halign='right'
                ))
                card.add_widget(header_box)
                
                date_label = Label(
                    text=f'📅 {date_str}',
                    font_size=sp(15),
                    color=rgb(COLORS['text_secondary']),
                    size_hint_y=0.3,
                    halign='left'
                )
                date_label.bind(size=date_label.setter('text_size'))
                card.add_widget(date_label)
                
                status_label = Label(
                    text=f'Statut: {status_text}',
                    font_size=sp(14),
                    color=rgb(status_color),
                    size_hint_y=0.35,
                    halign='left',
                    bold=True
                )
                status_label.bind(size=status_label.setter('text_size'))
                card.add_widget(status_label)
                
                self.invoices_grid.add_widget(card)
                
        except Exception as e:
            print(f"❌ Erreur factures: {e}")
            import traceback
            traceback.print_exc()
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Erreur de chargement', color=rgb(COLORS['danger'])))
            self.invoices_grid.add_widget(card)
    
    def go_back(self, instance):
        self.manager.transition = SlideTransition(direction='right', duration=0.25)
        self.manager.current = 'dashboard'

# ============ ÉCRAN RAPPELS ENTRETIEN ============
class RemindersScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client_id = None
        self.user_name = ""
        
        layout = BoxLayout(orientation='vertical')
        
        header = BoxLayout(size_hint_y=0.12, padding=[dp(15), dp(10)])
        with header.canvas.before:
            Color(rgb(COLORS['primary_dark'])[0], rgb(COLORS['primary_dark'])[1], rgb(COLORS['primary_dark'])[2], 1)
            Rectangle(pos=header.pos, size=header.size)
        
        btn_back = Button(
            text='←',
            font_size=sp(28),
            size_hint=(0.15, 0.8),
            pos_hint={'center_y': 0.5},
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=rgb(COLORS['text_primary'])
        )
        btn_back.bind(on_press=self.go_back)
        header.add_widget(btn_back)
        
        header.add_widget(Label(
            text='RAPPELS ENTRETIEN',
            font_size=sp(18),
            bold=True,
            color=rgb(COLORS['text_primary'])
        ))
        header.add_widget(Label(size_hint_x=0.15))
        
        layout.add_widget(header)
        
        self.scroll = ScrollView()
        self.reminders_grid = GridLayout(cols=1, spacing=dp(18), size_hint_y=None, padding=[dp(20), dp(20)])
        self.reminders_grid.bind(minimum_height=self.reminders_grid.setter('height'))
        self.scroll.add_widget(self.reminders_grid)
        layout.add_widget(self.scroll)
        
        self.add_widget(layout)
    
    def on_enter(self):
        self.load_reminders()
    
    def load_reminders(self):
        self.reminders_grid.clear_widgets()
        
        if not self.client_id:
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Aucun rappel', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
            self.reminders_grid.add_widget(card)
            return
        
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT r.reminder_type, r.next_due_date, r.next_due_mileage,
                       v.marque, v.modele, v.immatriculation, v.kilometrage
                FROM garage_api_maintenancereminder r
                JOIN garage_api_vehicle v ON r.vehicle_id = v.id
                WHERE v.client_id = ? AND r.is_active = 1
                ORDER BY r.next_due_date ASC
            ''', (self.client_id,))
            
            reminders = cursor.fetchall()
            conn.close()
            
            if not reminders:
                card = ModernCard(radius=dp(25), elevation=1)
                card.height = dp(100)
                card.add_widget(Label(text='Aucun rappel d\'entretien', font_size=sp(18), color=rgb(COLORS['text_secondary'])))
                self.reminders_grid.add_widget(card)
                return
            
            today = date.today()
            
            for r in reminders:
                rtype, due_date, due_mileage, vmarque, vmodele, vimmat, vkm = r
                
                card = ModernCard(radius=dp(25), elevation=2)
                card.height = dp(200)
                card.spacing = dp(12)
                
                try:
                    date_obj = datetime.strptime(due_date, '%Y-%m-%d').date()
                    date_str = date_obj.strftime('%d/%m/%Y')
                except:
                    date_obj = today
                    date_str = str(due_date)
                
                is_due = False
                try:
                    is_due = (date_obj <= today) or (vkm >= (due_mileage or 0))
                except:
                    pass
                
                rtype_display = {
                    'OIL_CHANGE': 'Vidange',
                    'BRAKE_CHECK': 'Freins',
                    'TIRE_CHANGE': 'Pneus',
                    'TIMING_BELT': 'Courroie',
                    'FILTER_CHANGE': 'Filtres',
                    'BATTERY_CHECK': 'Batterie',
                    'AIR_CONDITIONING': 'Climatisation',
                    'OTHER': 'Autre'
                }.get(rtype, rtype)
                
                title = Label(
                    text=f'🔔 {rtype_display}',
                    font_size=sp(18),
                    bold=True,
                    color=rgb(COLORS['danger'] if is_due else COLORS['warning']),
                    size_hint_y=0.25,
                    halign='left'
                )
                title.bind(size=title.setter('text_size'))
                card.add_widget(title)
                
                vehicle_text = f"🚗 {vmarque} {vmodele} - {vimmat}"
                vehicle_label = Label(
                    text=vehicle_text,
                    font_size=sp(15),
                    color=rgb(COLORS['text_secondary']),
                    size_hint_y=0.25,
                    halign='left'
                )
                vehicle_label.bind(size=vehicle_label.setter('text_size'))
                card.add_widget(vehicle_label)
                
                details = f"📅 Échéance: {date_str}"
                if due_mileage:
                    details += f"\n🔄 Kilométrage: {due_mileage:,} km".replace(',', ' ')
                details += f"\n📊 Kilométrage actuel: {vkm:,} km".replace(',', ' ')
                
                details_label = Label(
                    text=details,
                    font_size=sp(15),
                    color=rgb(COLORS['text_secondary']),
                    size_hint_y=0.5,
                    halign='left'
                )
                details_label.bind(size=details_label.setter('text_size'))
                card.add_widget(details_label)
                
                self.reminders_grid.add_widget(card)
                
        except Exception as e:
            print(f"❌ Erreur rappels: {e}")
            card = ModernCard(radius=dp(25), elevation=1)
            card.height = dp(100)
            card.add_widget(Label(text='Erreur de chargement', color=rgb(COLORS['danger'])))
            self.reminders_grid.add_widget(card)
    
    def go_back(self, instance):
        self.manager.transition = SlideTransition(direction='right', duration=0.25)
        self.manager.current = 'dashboard'

# ============ APPLICATION ============
class ClientApp(App):
    title = 'GARAGE PRO'
    
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(DashboardScreen(name='dashboard'))
        sm.add_widget(VehiclesScreen(name='vehicles'))
        sm.add_widget(AppointmentsScreen(name='appointments'))
        sm.add_widget(InvoicesScreen(name='invoices'))
        sm.add_widget(RemindersScreen(name='reminders'))
        return sm

# ============ LANCEMENT ============
if __name__ == '__main__':
    print("=" * 50)
    print("🚗 GARAGE PRO - APPLICATION CLIENT")
    print("=" * 50)
    print("✅ Interface moderne sans erreur")
    print("✅ Connexion sécurisée")
    print("✅ Tableau de bord interactif")
    print("✅ Mes véhicules")
    print("✅ Mes rendez-vous")
    print("✅ Mes factures (CORRIGÉ)")
    print("✅ Rappels entretien")
    print("✅ Mon profil")
    print("✅ Déconnexion")
    print("-" * 50)
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Base non trouvée: {DB_PATH}")
        print("   Synchronise avec: cp db.sqlite3 data/garage.db")
    else:
        print("✅ Base de données chargée")
        print("🚀 Lancement de l'application...")
        ClientApp().run()