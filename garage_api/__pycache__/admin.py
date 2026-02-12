from django.contrib import admin
from .models import (
    Client, Vehicle, Part, 
    Appointment, Intervention, InterventionLine,
    Invoice, MaintenanceReminder, GarageSettings
)

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'created_at')
    list_filter = ('city', 'created_at')
    search_fields = ('user__first_name', 'user__last_name', 'phone', 'city')
    ordering = ('user__last_name', 'user__first_name')
    
    # Méthode pour afficher le nom complet
    def nom_complet(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"
    nom_complet.short_description = 'Nom complet'
    
    def email(self, obj):
        return obj.user.email
    email.short_description = 'Email'
    
    def date_inscription(self, obj):
        return obj.created_at.date()
    date_inscription.short_description = 'Date inscription'

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('marque', 'modele', 'immatriculation', 'client_display', 'annee', 'kilometrage')
    list_filter = ('marque', 'carburant', 'annee')
    search_fields = ('immatriculation', 'marque', 'modele', 'vin')
    ordering = ('-created_at',)
    
    def client_display(self, obj):
        return f"{obj.client.user.get_full_name()}"
    client_display.short_description = 'Client'

@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ('reference', 'name', 'category', 'unit_price', 'quantity', 'min_quantity', 'stock_status')
    list_filter = ('category',)
    search_fields = ('reference', 'name', 'supplier')
    ordering = ('category', 'name')
    
    def stock_faible(self, obj):
        return obj.quantity <= obj.min_quantity
    stock_faible.boolean = True
    stock_faible.short_description = 'Stock faible'
    
    def stock_status(self, obj):
        if obj.quantity == 0:
            return 'RUPTURE'
        elif obj.quantity <= obj.min_quantity:
            return 'ALERTE'
        else:
            return 'OK'
    stock_status.short_description = 'Statut'

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('date', 'client_display', 'vehicle_display', 'service_type', 'status', 'estimated_duration')
    list_filter = ('status', 'service_type', 'date')
    search_fields = ('client__user__first_name', 'client__user__last_name', 'vehicle__immatriculation')
    ordering = ('-date',)
    
    def client_display(self, obj):
        return obj.client.user.get_full_name()
    client_display.short_description = 'Client'
    
    def vehicle_display(self, obj):
        return obj.vehicle.immatriculation
    vehicle_display.short_description = 'Véhicule'

@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ('id', 'vehicle_display', 'status', 'priority', 'mechanic', 'start_date', 'estimated_hours')
    list_filter = ('status', 'priority')
    search_fields = ('vehicle__immatriculation', 'diagnostic')
    ordering = ('-created_at',)
    
    def vehicle_display(self, obj):
        return obj.vehicle.immatriculation
    vehicle_display.short_description = 'Véhicule'

@admin.register(InterventionLine)
class InterventionLineAdmin(admin.ModelAdmin):
    list_display = ('intervention', 'part', 'quantity', 'unit_price', 'total_price')
    list_filter = ('intervention__status',)
    search_fields = ('part__name', 'part__reference')
    
    def total_price(self, obj):
        return obj.quantity * obj.unit_price
    total_price.short_description = 'Total'

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'intervention_display', 'invoice_date', 'due_date', 'total', 'payment_status')
    list_filter = ('payment_status', 'invoice_date')
    search_fields = ('invoice_number', 'intervention__vehicle__immatriculation')
    ordering = ('-invoice_date',)
    
    def intervention_display(self, obj):
        return f"Intervention #{obj.intervention.id}"
    intervention_display.short_description = 'Intervention'
    
    def total(self, obj):
        return f"{obj.total:.2f}€"
    total.short_description = 'Total TTC'
    
    def est_en_retard(self, obj):
        from django.utils import timezone
        return obj.payment_status != 'PAID' and timezone.now().date() > obj.due_date
    est_en_retard.boolean = True
    est_en_retard.short_description = 'En retard'

@admin.register(MaintenanceReminder)
class MaintenanceReminderAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'reminder_type', 'next_due_date', 'next_due_mileage', 'is_due_display')
    list_filter = ('reminder_type', 'is_active')
    search_fields = ('vehicle__immatriculation',)
    ordering = ('next_due_date',)
    
    def is_due_display(self, obj):
        if obj.is_due:
            return 'EN RETARD'
        else:
            return 'EN ATTENTE'
    is_due_display.short_description = 'Statut'

@admin.register(GarageSettings)
class GarageSettingsAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'phone', 'email', 'hourly_rate', 'tax_rate')
    
    def has_add_permission(self, request):
        # Permettre seulement un seul enregistrement
        return not GarageSettings.objects.exists()
    