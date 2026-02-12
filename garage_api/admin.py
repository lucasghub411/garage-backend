from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.contrib import admin

# Configuration du design admin - AJOUTE ÇA ICI !
admin.site.site_header = "🚗 Garage Pro - Administration"
admin.site.site_title = "Garage Pro"
admin.site.index_title = "📊 Tableau de bord"
admin.site.site_url = "/"

# ... le reste de ton admin.py (inchangé)
from .models import (
    Client, Vehicle, Part, Appointment, 
    Intervention, InterventionLine, Invoice, 
    MaintenanceReminder, GarageSettings, Statistics
)

# ============================================================
# ADMIN CLIENTS
# ============================================================
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_full_name', 'phone', 'city', 'get_vehicles_count', 'created_at']
    list_display_links = ['id', 'get_full_name']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'phone', 'city']
    list_filter = ['city', 'created_at']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Informations utilisateur', {
            'fields': ('user',)
        }),
        ('Coordonnées', {
            'fields': ('phone', 'address', 'city', 'postal_code')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.full_name
    get_full_name.short_description = 'Nom complet'
    get_full_name.admin_order_field = 'user__last_name'
    
    def get_vehicles_count(self, obj):
        count = obj.vehicles.count()
        return format_html('<span style="font-weight: bold; color: {};">{}</span>', 
                          '#28a745' if count > 0 else '#6c757d', count)
    get_vehicles_count.short_description = 'Véhicules'

# ============================================================
# ADMIN VÉHICULES
# ============================================================
@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ['id', 'immatriculation', 'marque', 'modele', 'annee', 'client_link', 'kilometrage']
    list_display_links = ['id', 'immatriculation']
    search_fields = ['immatriculation', 'vin', 'marque', 'modele', 'client__user__first_name', 'client__user__last_name']
    list_filter = ['marque', 'carburant', 'annee', 'created_at']
    autocomplete_fields = ['client']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Informations véhicule', {
            'fields': ('client', 'marque', 'modele', 'annee', 'immatriculation', 'vin')
        }),
        ('Caractéristiques', {
            'fields': ('couleur', 'carburant', 'kilometrage')
        }),
        ('Dates importantes', {
            'fields': ('date_achat', 'date_dernier_controle', 'prochain_controle')
        }),
        ('Notes et métadonnées', {
            'fields': ('notes', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def client_link(self, obj):
        if obj.client:
            url = f"/admin/garage_api/client/{obj.client.id}/change/"
            return format_html('<a href="{}">{}</a>', url, obj.client.full_name)
        return "-"
    client_link.short_description = 'Client'

# ============================================================
# ADMIN PIÈCES DÉTACHÉES
# ============================================================
@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ['reference', 'name', 'category', 'quantity', 'min_quantity', 'unit_price', 'status_colored', 'needs_reorder']
    list_display_links = ['reference', 'name']
    search_fields = ['reference', 'name', 'supplier_reference']
    list_filter = ['category', 'supplier']
    readonly_fields = ['created_at', 'updated_at', 'total_value', 'status']
    fieldsets = (
        ('Informations pièce', {
            'fields': ('reference', 'name', 'category')
        }),
        ('Fournisseur', {
            'fields': ('supplier', 'supplier_reference')
        }),
        ('Stock', {
            'fields': ('quantity', 'min_quantity', 'unit_price', 'location')
        }),
        ('Valeurs calculées', {
            'fields': ('total_value', 'status'),
            'classes': ('collapse',)
        }),
        ('Notes et métadonnées', {
            'fields': ('notes', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_colored(self, obj):
        colors = {
            'RUPTURE': '#dc3545',
            'ALERTE': '#ffc107',
            'OK': '#28a745',
        }
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', 
                          colors.get(obj.status, '#6c757d'), obj.status)
    status_colored.short_description = 'Statut stock'
    
    actions = ['reorder_selected']
    
    def reorder_selected(self, request, queryset):
        for part in queryset:
            part.quantity += part.min_quantity * 2
            part.save()
        self.message_user(request, f"{queryset.count()} pièces réapprovisionnées")
    reorder_selected.short_description = "Réapprovisionner les pièces sélectionnées"

# ============================================================
# ADMIN RENDEZ-VOUS
# ============================================================
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['uuid_short', 'date_formatted', 'client_link', 'vehicle_link', 'service_type', 'status_colored', 'is_past_due']
    list_display_links = ['uuid_short', 'date_formatted']
    search_fields = ['client__user__first_name', 'client__user__last_name', 'vehicle__immatriculation', 'description']
    list_filter = ['status', 'service_type', 'date', 'created_at']
    autocomplete_fields = ['client', 'vehicle']
    readonly_fields = ['uuid', 'created_at', 'updated_at', 'is_past_due']
    date_hierarchy = 'date'
    fieldsets = (
        ('Informations rendez-vous', {
            'fields': ('uuid', 'client', 'vehicle', 'date', 'service_type')
        }),
        ('Détails', {
            'fields': ('description', 'estimated_duration', 'mechanic_notes')
        }),
        ('Statut', {
            'fields': ('status', 'is_past_due')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def uuid_short(self, obj):
        return str(obj.uuid)[:8] + '...'
    uuid_short.short_description = 'UUID'
    
    def date_formatted(self, obj):
        return obj.date.strftime('%d/%m/%Y %H:%M')
    date_formatted.short_description = 'Date'
    date_formatted.admin_order_field = 'date'
    
    def client_link(self, obj):
        url = f"/admin/garage_api/client/{obj.client.id}/change/"
        return format_html('<a href="{}">{}</a>', url, obj.client.full_name)
    client_link.short_description = 'Client'
    
    def vehicle_link(self, obj):
        url = f"/admin/garage_api/vehicle/{obj.vehicle.id}/change/"
        return format_html('<a href="{}">{}</a>', url, f"{obj.vehicle.marque} {obj.vehicle.modele}")
    vehicle_link.short_description = 'Véhicule'
    
    def status_colored(self, obj):
        colors = {
            'CONFIRME': '#28a745',
            'EN_ATTENTE': '#ffc107',
            'ANNULE': '#dc3545',
            'TERMINE': '#17a2b8',
            'ABSENT': '#6c757d',
        }
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', 
                          colors.get(obj.status, '#6c757d'), obj.get_status_display())
    status_colored.short_description = 'Statut'

# ============================================================
# ADMIN INTERVENTIONS
# ============================================================
class InterventionLineInline(admin.TabularInline):
    model = InterventionLine
    extra = 1
    autocomplete_fields = ['part']
    fields = ['part', 'quantity', 'unit_price', 'total_price']
    readonly_fields = ['total_price']

@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ['id', 'vehicle_link', 'date_short', 'priority_colored', 'status_colored', 'estimated_hours', 'actual_hours']
    list_display_links = ['id', 'vehicle_link']
    search_fields = ['vehicle__immatriculation', 'diagnostic', 'work_to_do']
    list_filter = ['status', 'priority', 'created_at']
    autocomplete_fields = ['vehicle', 'mechanic', 'appointment']
    readonly_fields = ['created_at', 'updated_at', 'labor_cost']
    date_hierarchy = 'start_date'
    inlines = [InterventionLineInline]
    fieldsets = (
        ('Liens', {
            'fields': ('appointment', 'vehicle', 'mechanic')
        }),
        ('Diagnostic et travaux', {
            'fields': ('diagnostic', 'work_to_do')
        }),
        ('Planning', {
            'fields': ('priority', 'status', 'start_date', 'end_date', 'estimated_hours', 'actual_hours')
        }),
        ('Coûts', {
            'fields': ('labor_cost',),
            'classes': ('collapse',)
        }),
        ('Notes', {
            'fields': ('internal_notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def vehicle_link(self, obj):
        url = f"/admin/garage_api/vehicle/{obj.vehicle.id}/change/"
        return format_html('<a href="{}">{}</a>', url, f"{obj.vehicle.marque} {obj.vehicle.modele} ({obj.vehicle.immatriculation})")
    vehicle_link.short_description = 'Véhicule'
    
    def date_short(self, obj):
        if obj.start_date:
            return obj.start_date.strftime('%d/%m/%Y')
        return '-'
    date_short.short_description = 'Date début'
    
    def priority_colored(self, obj):
        colors = {
            'HAUTE': '#dc3545',
            'MOYENNE': '#ffc107',
            'BASSE': '#28a745',
        }
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', 
                          colors.get(obj.priority, '#6c757d'), obj.get_priority_display())
    priority_colored.short_description = 'Priorité'
    
    def status_colored(self, obj):
        colors = {
            'EN_ATTENTE': '#ffc107',
            'EN_COURS': '#17a2b8',
            'TERMINE': '#28a745',
            'FACTURE': '#6610f2',
            'ANNULE': '#dc3545',
        }
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', 
                          colors.get(obj.status, '#6c757d'), obj.get_status_display())
    status_colored.short_description = 'Statut'

# ============================================================
# ADMIN LIGNES D'INTERVENTION
# ============================================================
@admin.register(InterventionLine)
class InterventionLineAdmin(admin.ModelAdmin):
    list_display = ['id', 'intervention_link', 'part_link', 'quantity', 'unit_price', 'total_price']
    list_filter = ['intervention__status', 'part__category']
    autocomplete_fields = ['intervention', 'part']
    readonly_fields = ['total_price']
    
    def intervention_link(self, obj):
        url = f"/admin/garage_api/intervention/{obj.intervention.id}/change/"
        return format_html('<a href="{}">Intervention #{}</a>', url, obj.intervention.id)
    intervention_link.short_description = 'Intervention'
    
    def part_link(self, obj):
        url = f"/admin/garage_api/part/{obj.part.id}/change/"
        return format_html('<a href="{}">{}</a>', url, obj.part.name)
    part_link.short_description = 'Pièce'

# ============================================================
# ADMIN FACTURES - CORRIGÉ SANS ERREUR
# ============================================================
@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'intervention_link', 'invoice_date', 'due_date', 'total_colored', 'payment_status_colored', 'is_overdue']
    list_display_links = ['invoice_number']
    search_fields = ['invoice_number', 'intervention__vehicle__immatriculation']
    list_filter = ['payment_status', 'payment_method', 'invoice_date']
    autocomplete_fields = ['intervention']
    date_hierarchy = 'invoice_date'
    
    # Champs en lecture seule
    readonly_fields = ['invoice_number', 'invoice_date', 'subtotal', 'tax_amount', 'total', 'is_overdue', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations facture', {
            'fields': ('invoice_number', 'intervention', 'invoice_date', 'due_date')
        }),
        ('Paiement', {
            'fields': ('payment_method', 'payment_status', 'payment_date')
        }),
        ('Montants', {
            'fields': ('subtotal', 'tax_rate', 'tax_amount', 'total'),
            'classes': ('collapse',)
        }),
        ('Statut', {
            'fields': ('is_overdue',)
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def intervention_link(self, obj):
        if obj.intervention:
            url = f"/admin/garage_api/intervention/{obj.intervention.id}/change/"
            return format_html('<a href="{}">Intervention #{}</a>', url, obj.intervention.id)
        return "-"
    intervention_link.short_description = 'Intervention'
    
    def total_colored(self, obj):
        if obj.payment_status == 'PAID':
            color = '#28a745'
        else:
            color = '#dc3545'
        return format_html('<span style="font-weight: bold; color: {};">{:.2f} €</span>', color, obj.total)
    total_colored.short_description = 'Total TTC'
    total_colored.admin_order_field = 'total'
    
    def payment_status_colored(self, obj):
        colors = {
            'DRAFT': '#6c757d',
            'SENT': '#17a2b8',
            'PAID': '#28a745',
            'OVERDUE': '#dc3545',
            'CANCELLED': '#6c757d',
        }
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', 
                          colors.get(obj.payment_status, '#6c757d'), obj.get_payment_status_display())
    payment_status_colored.short_description = 'Statut paiement'
    
    actions = ['mark_as_paid', 'mark_as_sent']
    
    def mark_as_paid(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(payment_status='PAID', payment_date=timezone.now().date())
        self.message_user(request, f"{updated} facture(s) marquée(s) comme payée(s)")
    mark_as_paid.short_description = "Marquer comme payée(s)"
    
    def mark_as_sent(self, request, queryset):
        updated = queryset.update(payment_status='SENT')
        self.message_user(request, f"{updated} facture(s) marquée(s) comme envoyée(s)")
    mark_as_sent.short_description = "Marquer comme envoyée(s)"

# ============================================================
# ADMIN RAPPELS D'ENTRETIEN
# ============================================================
@admin.register(MaintenanceReminder)
class MaintenanceReminderAdmin(admin.ModelAdmin):
    list_display = ['id', 'vehicle_link', 'reminder_type', 'next_due_date', 'next_due_mileage', 'status_colored']
    list_filter = ['reminder_type', 'is_active', 'next_due_date']
    search_fields = ['vehicle__immatriculation', 'description']
    autocomplete_fields = ['vehicle']
    readonly_fields = ['is_due', 'status']
    date_hierarchy = 'next_due_date'
    
    def vehicle_link(self, obj):
        url = f"/admin/garage_api/vehicle/{obj.vehicle.id}/change/"
        return format_html('<a href="{}">{}</a>', url, f"{obj.vehicle.marque} {obj.vehicle.modele}")
    vehicle_link.short_description = 'Véhicule'
    
    def status_colored(self, obj):
        colors = {
            'EN_RETARD': '#dc3545',
            'EN_ATTENTE': '#ffc107',
            'INACTIF': '#6c757d',
        }
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', 
                          colors.get(obj.status, '#6c757d'), obj.status)
    status_colored.short_description = 'Statut'

# ============================================================
# ADMIN PARAMÈTRES DU GARAGE
# ============================================================
@admin.register(GarageSettings)
class GarageSettingsAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'phone', 'email', 'siret', 'hourly_rate']
    
    def has_add_permission(self, request):
        return False if GarageSettings.objects.exists() else True
    
    def has_delete_permission(self, request, obj=None):
        return False

# ============================================================
# ADMIN STATISTIQUES
# ============================================================
@admin.register(Statistics)
class StatisticsAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_appointments', 'total_interventions', 'total_revenue', 'parts_used']
    list_filter = ['date']
    date_hierarchy = 'date'
    readonly_fields = ['date', 'total_appointments', 'total_interventions', 'total_revenue', 'parts_used', 'avg_intervention_time']
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False

# ============================================================
# ADMIN UTILISATEURS
# ============================================================
admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'has_client_profile']
    list_filter = ['is_staff', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    def has_client_profile(self, obj):
        try:
            client = obj.client_profile
            return format_html('<span style="color: #28a745;">✓ Client</span>')
        except:
            return format_html('<span style="color: #6c757d;">✗</span>')
    has_client_profile.short_description = 'Profil client'