from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid

# Modèle Client
class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    phone = models.CharField(max_length=20, verbose_name="Téléphone", blank=True, default="")
    address = models.TextField(verbose_name="Adresse", blank=True, default="")
    city = models.CharField(max_length=100, verbose_name="Ville", blank=True, default="")
    postal_code = models.CharField(max_length=10, verbose_name="Code postal", blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.phone if self.phone else 'Pas de téléphone'}"
    
    @property
    def full_name(self):
        return self.user.get_full_name()
    
    @property
    def email(self):
        return self.user.email

# Modèle Véhicule
class Vehicle(models.Model):
    MARQUE_CHOICES = [
        ('PEUGEOT', 'Peugeot'),
        ('RENAULT', 'Renault'),
        ('CITROEN', 'Citroën'),
        ('VOLKSWAGEN', 'Volkswagen'),
        ('AUDI', 'Audi'),
        ('BMW', 'BMW'),
        ('MERCEDES', 'Mercedes'),
        ('TOYOTA', 'Toyota'),
        ('NISSAN', 'Nissan'),
        ('FORD', 'Ford'),
        ('OPEL', 'Opel'),
        ('FIAT', 'Fiat'),
        ('AUTRE', 'Autre'),
    ]
    
    CARBURANT_CHOICES = [
        ('ESSENCE', 'Essence'),
        ('DIESEL', 'Diesel'),
        ('HYBRIDE', 'Hybride'),
        ('ELECTRIQUE', 'Électrique'),
        ('GPL', 'GPL'),
    ]
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='vehicles', verbose_name="Propriétaire")
    marque = models.CharField(max_length=50, choices=MARQUE_CHOICES, verbose_name="Marque")
    modele = models.CharField(max_length=100, verbose_name="Modèle")
    annee = models.IntegerField(
        verbose_name="Année",
        validators=[
            MinValueValidator(1900),
            MaxValueValidator(2024)
        ]
    )
    immatriculation = models.CharField(max_length=20, unique=True, verbose_name="Immatriculation")
    vin = models.CharField(max_length=17, unique=True, blank=True, null=True, verbose_name="N° de série (VIN)")
    couleur = models.CharField(max_length=30, blank=True, null=True, verbose_name="Couleur")
    carburant = models.CharField(max_length=20, choices=CARBURANT_CHOICES, verbose_name="Type de carburant")
    kilometrage = models.IntegerField(verbose_name="Kilométrage actuel", default=0)
    date_achat = models.DateField(blank=True, null=True, verbose_name="Date d'achat")
    date_dernier_controle = models.DateField(blank=True, null=True, verbose_name="Date dernier contrôle technique")
    prochain_controle = models.DateField(blank=True, null=True, verbose_name="Prochain contrôle")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Véhicule"
        verbose_name_plural = "Véhicules"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.marque} {self.modele} - {self.immatriculation}"
    
    def save(self, *args, **kwargs):
        if self.kilometrage < 0:
            raise ValueError("Le kilométrage ne peut pas être négatif")
        super().save(*args, **kwargs)

# Modèle Pièce Détachée
class Part(models.Model):
    CATEGORY_CHOICES = [
        ('MOTEUR', 'Moteur'),
        ('FREINAGE', 'Freinage'),
        ('SUSPENSION', 'Suspension'),
        ('TRANSMISSION', 'Transmission'),
        ('ELECTRIQUE', 'Électrique'),
        ('CARROSSERIE', 'Carrosserie'),
        ('VISIBILITE', 'Visibilité'),
        ('CLIMATISATION', 'Climatisation'),
        ('FILTRATION', 'Filtration'),
        ('LUBRIFIANT', 'Lubrifiant'),
        ('DIVERS', 'Divers'),
    ]
    
    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")
    name = models.CharField(max_length=200, verbose_name="Nom de la pièce")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, verbose_name="Catégorie")
    supplier = models.CharField(max_length=200, blank=True, null=True, verbose_name="Fournisseur")
    supplier_reference = models.CharField(max_length=50, blank=True, null=True, verbose_name="Référence fournisseur")
    quantity = models.IntegerField(default=0, verbose_name="Quantité en stock")
    min_quantity = models.IntegerField(default=5, verbose_name="Quantité minimale")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire HT")
    location = models.CharField(max_length=100, blank=True, null=True, verbose_name="Emplacement")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Pièce détachée"
        verbose_name_plural = "Pièces détachées"
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.reference} - {self.name}"
    
    @property
    def total_value(self):
        qty = self.quantity if self.quantity is not None else 0
        price = self.unit_price if self.unit_price is not None else 0
        return qty * price
    
    @property
    def needs_reorder(self):
        return self.quantity <= self.min_quantity
    
    @property
    def status(self):
        if self.quantity == 0:
            return 'RUPTURE'
        elif self.quantity <= self.min_quantity:
            return 'ALERTE'
        else:
            return 'OK'

# ============================================================
# MODÈLE RENDEZ-VOUS - CORRIGÉ SANS ERREUR
# ============================================================
class Appointment(models.Model):
    SERVICE_CHOICES = [
        ('REVISION', 'Révision'),
        ('REPARATION', 'Réparation'),
        ('CONTROLE', 'Contrôle technique'),
        ('CARROSSERIE', 'Carrosserie'),
        ('CLIMATISATION', 'Climatisation'),
        ('FREINAGE', 'Freinage'),
        ('VIDANGE', 'Vidange'),
        ('DIAGNOSTIC', 'Diagnostic'),
        ('AUTRE', 'Autre'),
    ]
    
    STATUS_CHOICES = [
        ('CONFIRME', 'Confirmé'),
        ('EN_ATTENTE', 'En attente'),
        ('ANNULE', 'Annulé'),
        ('TERMINE', 'Terminé'),
        ('ABSENT', 'Absent'),
    ]
    
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='appointments', verbose_name="Client")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='appointments', verbose_name="Véhicule")
    date = models.DateTimeField(verbose_name="Date et heure")
    service_type = models.CharField(max_length=50, choices=SERVICE_CHOICES, verbose_name="Type de service")
    description = models.TextField(verbose_name="Description")
    estimated_duration = models.IntegerField(verbose_name="Durée estimée (minutes)", default=60)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='EN_ATTENTE', verbose_name="Statut")
    mechanic_notes = models.TextField(blank=True, null=True, verbose_name="Notes du mécanicien")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ['date']
    
    def __str__(self):
        return f"RDV {self.date.strftime('%d/%m/%Y %H:%M')} - {self.client.full_name}"
    
    @property
    def is_past_due(self):
        """Vérifie si le rendez-vous est dépassé - CORRIGÉ"""
        if self.date is None:
            return False
        if self.status != 'EN_ATTENTE':
            return False
        return self.date < timezone.now()
    
    def get_status_color(self):
        colors = {
            'CONFIRME': 'success',
            'EN_ATTENTE': 'warning',
            'ANNULE': 'danger',
            'TERMINE': 'info',
            'ABSENT': 'secondary',
        }
        return colors.get(self.status, 'secondary')

# Modèle Intervention (Ordre de Réparation)
class Intervention(models.Model):
    PRIORITY_CHOICES = [
        ('HAUTE', 'Haute'),
        ('MOYENNE', 'Moyenne'),
        ('BASSE', 'Basse'),
    ]
    
    STATUS_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('EN_COURS', 'En cours'),
        ('TERMINE', 'Terminé'),
        ('FACTURE', 'Facturé'),
        ('ANNULE', 'Annulé'),
    ]
    
    appointment = models.OneToOneField(
        Appointment, 
        on_delete=models.CASCADE, 
        related_name='intervention',
        blank=True, 
        null=True,
        verbose_name="Rendez-vous associé"
    )
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='interventions', verbose_name="Véhicule")
    mechanic = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Mécanicien")
    diagnostic = models.TextField(verbose_name="Diagnostic")
    work_to_do = models.TextField(verbose_name="Travaux à réaliser")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MOYENNE', verbose_name="Priorité")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='EN_ATTENTE', verbose_name="Statut")
    start_date = models.DateTimeField(null=True, blank=True, verbose_name="Date de début")
    end_date = models.DateTimeField(null=True, blank=True, verbose_name="Date de fin")
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Heures estimées")
    actual_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="Heures réelles")
    internal_notes = models.TextField(blank=True, null=True, verbose_name="Notes internes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Intervention"
        verbose_name_plural = "Interventions"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Intervention #{self.id} - {self.vehicle}"
    
    @property
    def labor_cost(self):
        hourly_rate = 60
        try:
            from .models import GarageSettings
            settings = GarageSettings.get_instance()
            hourly_rate = float(settings.hourly_rate)
        except:
            pass
        
        hours = 0
        if self.actual_hours is not None:
            hours = float(self.actual_hours)
        elif self.estimated_hours is not None:
            hours = float(self.estimated_hours)
        
        return hours * hourly_rate

# Modèle Ligne d'intervention
class InterventionLine(models.Model):
    intervention = models.ForeignKey(Intervention, on_delete=models.CASCADE, related_name='lines')
    part = models.ForeignKey(Part, on_delete=models.PROTECT, verbose_name="Pièce")
    quantity = models.IntegerField(verbose_name="Quantité utilisée", default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix unitaire au moment de l'utilisation", default=0)
    
    class Meta:
        verbose_name = "Ligne d'intervention"
        verbose_name_plural = "Lignes d'intervention"
    
    def __str__(self):
        return f"{self.quantity}x {self.part.name}"
    
    @property
    def total_price(self):
        qty = self.quantity if self.quantity is not None else 0
        price = self.unit_price if self.unit_price is not None else 0
        return qty * price

# Modèle Facture
class Invoice(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Espèces'),
        ('CARD', 'Carte bancaire'),
        ('CHECK', 'Chèque'),
        ('TRANSFER', 'Virement'),
        ('OTHER', 'Autre'),
    ]
    
    STATUS_CHOICES = [
        ('DRAFT', 'Brouillon'),
        ('SENT', 'Envoyée'),
        ('PAID', 'Payée'),
        ('OVERDUE', 'En retard'),
        ('CANCELLED', 'Annulée'),
    ]
    
    intervention = models.OneToOneField(Intervention, on_delete=models.CASCADE, related_name='invoice', verbose_name="Intervention")
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name="Numéro de facture")
    invoice_date = models.DateField(auto_now_add=True, verbose_name="Date de facturation")
    due_date = models.DateField(verbose_name="Date d'échéance", null=True, blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name="Mode de paiement", blank=True, null=True)
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT', verbose_name="Statut de paiement")
    payment_date = models.DateField(null=True, blank=True, verbose_name="Date de paiement")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=20.0, verbose_name="Taux de TVA (%)")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Facture"
        verbose_name_plural = "Factures"
        ordering = ['-invoice_date']
    
    def __str__(self):
        return f"Facture {self.invoice_number} - {self.intervention.vehicle}"
    
    @property
    def subtotal(self):
        try:
            parts_cost = sum(line.total_price for line in self.intervention.lines.all())
            return self.intervention.labor_cost + parts_cost
        except:
            return 0
    
    @property
    def tax_amount(self):
        try:
            return (self.subtotal * float(self.tax_rate)) / 100
        except:
            return 0
    
    @property
    def total(self):
        return self.subtotal + self.tax_amount
    
    @property
    def is_overdue(self):
        if self.payment_status == 'PAID':
            return False
        if self.due_date is None:
            return False
        from django.utils import timezone
        return timezone.now().date() > self.due_date
    
    def generate_invoice_number(self):
        if not self.invoice_number:
            year_month = timezone.now().strftime('%Y%m')
            last_invoice = Invoice.objects.filter(
                invoice_number__startswith=f'FACT-{year_month}-'
            ).order_by('invoice_number').last()
            
            if last_invoice:
                last_number = int(last_invoice.invoice_number.split('-')[2])
                new_number = last_number + 1
            else:
                new_number = 1
            
            self.invoice_number = f'FACT-{year_month}-{new_number:04d}'
    
    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.generate_invoice_number()
        super().save(*args, **kwargs)

# Modèle Rappel d'Entretien
class MaintenanceReminder(models.Model):
    REMINDER_TYPE_CHOICES = [
        ('OIL_CHANGE', 'Vidange'),
        ('BRAKE_CHECK', 'Freins'),
        ('TIRE_CHANGE', 'Pneus'),
        ('TIMING_BELT', 'Courroie de distribution'),
        ('FILTER_CHANGE', 'Filtres'),
        ('BATTERY_CHECK', 'Batterie'),
        ('AIR_CONDITIONING', 'Climatisation'),
        ('OTHER', 'Autre'),
    ]
    
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='reminders', verbose_name="Véhicule")
    reminder_type = models.CharField(max_length=50, choices=REMINDER_TYPE_CHOICES, verbose_name="Type de rappel")
    description = models.TextField(verbose_name="Description")
    last_done_date = models.DateField(verbose_name="Date du dernier entretien")
    last_done_mileage = models.IntegerField(verbose_name="Kilométrage du dernier entretien")
    next_due_mileage = models.IntegerField(verbose_name="Kilométrage prochain entretien")
    next_due_date = models.DateField(verbose_name="Date prochain entretien")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Rappel d'entretien"
        verbose_name_plural = "Rappels d'entretien"
        ordering = ['next_due_date']
    
    def __str__(self):
        return f"Rappel {self.reminder_type} - {self.vehicle}"
    
    @property
    def is_due(self):
        if not self.is_active:
            return False
        today = timezone.now().date()
        due_date = self.next_due_date if self.next_due_date is not None else today
        due_mileage = self.next_due_mileage if self.next_due_mileage is not None else 0
        return (due_date <= today or self.vehicle.kilometrage >= due_mileage)
    
    @property
    def status(self):
        if not self.is_active:
            return 'INACTIF'
        elif self.is_due:
            return 'EN_RETARD'
        else:
            return 'EN_ATTENTE'

# Modèle pour les paramètres du garage
class GarageSettings(models.Model):
    company_name = models.CharField(max_length=200, default="Garage AutoPro", verbose_name="Nom du garage")
    address = models.TextField(default="", verbose_name="Adresse")
    phone = models.CharField(max_length=20, default="", verbose_name="Téléphone")
    email = models.EmailField(default="contact@garage-autopro.com", verbose_name="Email")
    siret = models.CharField(max_length=14, blank=True, null=True, verbose_name="SIRET")
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=60.00, verbose_name="Taux horaire (€)")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=20.0, verbose_name="Taux de TVA (%)")
    
    class Meta:
        verbose_name = "Paramètres du garage"
        verbose_name_plural = "Paramètres du garage"
    
    def __str__(self):
        return f"Paramètres - {self.company_name}"
    
    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    
    @classmethod
    def get_instance(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

# Modèle pour les statistiques
class Statistics(models.Model):
    date = models.DateField(unique=True, verbose_name="Date")
    total_appointments = models.IntegerField(default=0, verbose_name="Nombre total de rendez-vous")
    total_interventions = models.IntegerField(default=0, verbose_name="Nombre total d'interventions")
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Chiffre d'affaires")
    parts_used = models.IntegerField(default=0, verbose_name="Pièces utilisées")
    avg_intervention_time = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Temps moyen d'intervention")
    
    class Meta:
        verbose_name = "Statistique"
        verbose_name_plural = "Statistiques"
        ordering = ['-date']
    
    def __str__(self):
        return f"Statistiques du {self.date}"