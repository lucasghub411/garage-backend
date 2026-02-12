from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Sum, F, Count
from django.utils import timezone
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden
from datetime import timedelta
import json

from .models import Client, Vehicle, Appointment, Intervention, Part, Invoice, MaintenanceReminder

# ==================== VUES PUBLIQUES ====================
def home(request):
    """Page d'accueil publique"""
    return render(request, 'home.html')

# ==================== REDIRECTION ====================
@login_required
def dashboard_redirect(request):
    """Redirige vers le dashboard approprié selon le rôle"""
    if request.user.is_staff:
        return redirect('admin_dashboard')
    return redirect('client_dashboard')

# ==================== DASHBOARD ADMIN ====================
@login_required
@staff_member_required
def admin_dashboard(request):
    today = timezone.now().date()
    month_ago = today - timedelta(days=30)

    # Données principales
    appointments_today = Appointment.objects.filter(date__date=today)
    repair_orders_active = Intervention.objects.filter(status='EN_COURS')
    stock_alerts = Part.objects.filter(quantity__lte=F('min_quantity'))

    # Chiffre d'affaires mensuel
    monthly_revenue = Invoice.objects.filter(
        invoice_date__gte=month_ago,
        payment_status='PAID'
    ).aggregate(total=Sum('total'))['total'] or 0

    # Données pour Chart.js (6 derniers mois)
    revenue_labels = []
    revenue_data = []
    for i in range(5, -1, -1):
        month = today - timedelta(days=i*30)
        month_start = month.replace(day=1)
        # Fin du mois
        next_month = (month_start + timedelta(days=31)).replace(day=1)
        month_end = next_month - timedelta(days=1)

        month_revenue = Invoice.objects.filter(
            invoice_date__range=[month_start, month_end],
            payment_status='PAID'
        ).aggregate(total=Sum('total'))['total'] or 0

        revenue_labels.append(month_start.strftime('%b %Y'))
        revenue_data.append(float(month_revenue))

    context = {
        'today': today,
        'appointments_today': appointments_today,
        'repair_orders_active': repair_orders_active,
        'stock_alerts': stock_alerts,
        'monthly_revenue': monthly_revenue,
        'total_clients': Client.objects.count(),
        'total_vehicles': Vehicle.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'total_interventions': Intervention.objects.count(),
        'revenue_labels': revenue_labels,
        'revenue_data': revenue_data,
    }

    return render(request, 'admin/dashboard.html', context)

# ==================== DASHBOARD CLIENT ====================
@login_required
def client_dashboard(request):
    client, _ = Client.objects.get_or_create(user=request.user)

    vehicles = client.vehicles.all()
    appointments = client.appointments.all()[:5]
    
    # CORRIGÉ : intervention__vehicle__client au lieu de vehicle__owner
    recent_invoices = Invoice.objects.filter(
        intervention__vehicle__client=client
    ).order_by('-invoice_date')[:5]

    context = {
        'client': client,
        'vehicles': vehicles,
        'appointments': appointments,
        'recent_invoices': recent_invoices,
    }

    return render(request, 'client/dashboard.html', context)

# ==================== CLIENTS ADMIN ====================
@login_required
@staff_member_required
def admin_clients_list(request):
    clients = Client.objects.all()
    return render(request, 'admin/clients/list.html', {'clients': clients})

# ==================== VÉHICULES CLIENT ====================
@login_required
def client_vehicles_list(request):
    try:
        vehicles = request.user.client_profile.vehicles.all()
    except:
        vehicles = []
    return render(request, 'client/vehicles/list.html', {'vehicles': vehicles})

@login_required
def client_vehicle_detail(request, vehicle_id):
    """Détails d'un véhicule spécifique"""
    try:
        # CORRIGÉ : client= au lieu de owner=
        vehicle = get_object_or_404(Vehicle, id=vehicle_id, client=request.user.client_profile)
        
        # Récupère les rendez-vous et interventions liés
        appointments = vehicle.appointments.all()[:10]
        interventions = vehicle.interventions.all()[:10]
        
        # CORRIGÉ : intervention__vehicle= au lieu de vehicle=
        invoices = Invoice.objects.filter(
            intervention__vehicle=vehicle
        )[:10]
        
        context = {
            'vehicle': vehicle,
            'appointments': appointments,
            'interventions': interventions,
            'invoices': invoices,
        }
        
        return render(request, 'client/vehicles/detail.html', context)
        
    except Exception as e:
        messages.error(request, "Véhicule non trouvé ou vous n'avez pas accès à ce véhicule.")
        return redirect('client_vehicles_list')

# ==================== RENDEZ-VOUS CLIENT ====================
@login_required
def client_appointments_list(request):
    """Liste tous les rendez-vous du client"""
    try:
        client = request.user.client_profile
        appointments = client.appointments.all().order_by('-date', '-time')
        
        # Séparer les rendez-vous à venir et passés
        upcoming = []
        past = []
        now = timezone.now()
        
        for appointment in appointments:
            appointment_datetime = timezone.datetime.combine(
                appointment.date, 
                appointment.time
            ).replace(tzinfo=timezone.get_current_timezone())
            
            if appointment_datetime > now:
                upcoming.append(appointment)
            else:
                past.append(appointment)
        
        context = {
            'upcoming_appointments': upcoming,
            'past_appointments': past,
        }
        
        return render(request, 'client/appointments/list.html', context)
        
    except Exception as e:
        messages.error(request, "Erreur lors du chargement de vos rendez-vous.")
        return redirect('client_dashboard')

@login_required
def client_appointment_create(request):
    """Crée un nouveau rendez-vous"""
    if request.method == 'POST':
        try:
            client = request.user.client_profile
            vehicle_id = request.POST.get('vehicle')
            date = request.POST.get('date')
            time = request.POST.get('time')
            service_type = request.POST.get('service_type')
            description = request.POST.get('description', '')
            
            # CORRIGÉ : client= au lieu de owner=
            vehicle = get_object_or_404(Vehicle, id=vehicle_id, client=client)
            
            # Créer le rendez-vous
            appointment = Appointment.objects.create(
                vehicle=vehicle,
                date=date,
                time=time,
                service_type=service_type,
                description=description,
                status='pending'
            )
            
            messages.success(request, "Rendez-vous créé avec succès !")
            return redirect('client_appointments_list')
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la création du rendez-vous: {str(e)}")
            return redirect('client_appointments_list')
    
    else:
        try:
            client = request.user.client_profile
            vehicles = client.vehicles.all()
            
            context = {
                'vehicles': vehicles,
                'today': timezone.now().date().isoformat(),
                'min_date': timezone.now().date().isoformat(),
            }
            
            return render(request, 'client/appointments/create.html', context)
            
        except Exception as e:
            messages.error(request, "Erreur lors du chargement du formulaire.")
            return redirect('client_appointments_list')

@login_required
def client_appointment_detail(request, appointment_id):
    """Détails d'un rendez-vous spécifique"""
    try:
        client = request.user.client_profile
        appointment = get_object_or_404(Appointment, id=appointment_id)
        
        # CORRIGÉ : .client au lieu de .owner
        if appointment.vehicle.client != client:
            messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
            return redirect('client_appointments_list')
        
        context = {
            'appointment': appointment,
        }
        
        return render(request, 'client/appointments/detail.html', context)
        
    except Exception as e:
        messages.error(request, "Rendez-vous non trouvé.")
        return redirect('client_appointments_list')

@login_required
def client_appointment_cancel(request, appointment_id):
    """Annule un rendez-vous"""
    try:
        client = request.user.client_profile
        appointment = get_object_or_404(Appointment, id=appointment_id)
        
        # CORRIGÉ : .client au lieu de .owner
        if appointment.vehicle.client != client:
            messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
            return redirect('client_appointments_list')
        
        appointment_datetime = timezone.datetime.combine(
            appointment.date, 
            appointment.time
        ).replace(tzinfo=timezone.get_current_timezone())
        
        if appointment_datetime < timezone.now():
            messages.error(request, "Impossible d'annuler un rendez-vous passé.")
            return redirect('client_appointment_detail', appointment_id=appointment_id)
        
        if request.method == 'POST':
            appointment.status = 'cancelled'
            appointment.save()
            
            messages.success(request, "Rendez-vous annulé avec succès.")
            return redirect('client_appointments_list')
        
        else:
            context = {
                'appointment': appointment,
            }
            
            return render(request, 'client/appointments/cancel.html', context)
            
    except Exception as e:
        messages.error(request, "Erreur lors de l'annulation du rendez-vous.")
        return redirect('client_appointments_list')

# ==================== FACTURES CLIENT ====================
@login_required
def client_invoices_list(request):
    """Liste toutes les factures du client avec statistiques"""
    try:
        client = request.user.client_profile
        
        # CORRIGÉ : intervention__vehicle__client au lieu de vehicle__owner
        invoices = Invoice.objects.filter(
            intervention__vehicle__client=client
        ).order_by('-invoice_date')
        
        # Statistiques
        total_paid = invoices.filter(payment_status='PAID').aggregate(
            total=Sum('total')
        )['total'] or 0
        
        total_pending = invoices.filter(payment_status='PENDING').aggregate(
            total=Sum('total')
        )['total'] or 0
        
        total_overdue = invoices.filter(
            payment_status='PENDING',
            due_date__lt=timezone.now().date()
        ).aggregate(total=Sum('total'))['total'] or 0
        
        # Données pour les graphiques
        invoices_by_status = invoices.values('payment_status').annotate(
            count=Count('id'),
            total_amount=Sum('total')
        )
        
        # Préparer les données pour Chart.js
        status_labels = []
        status_data = []
        status_colors = []
        
        for item in invoices_by_status:
            status = item['payment_status']
            if status == 'PAID':
                status_labels.append('Payées')
                status_data.append(item['count'])
                status_colors.append('#28a745')  # Vert
            elif status == 'PENDING':
                status_labels.append('En attente')
                status_data.append(item['count'])
                status_colors.append('#ffc107')  # Jaune
            elif status == 'OVERDUE':
                status_labels.append('En retard')
                status_data.append(item['count'])
                status_colors.append('#dc3545')  # Rouge
        
        # Factures par mois (6 derniers mois)
        monthly_invoices = []
        for i in range(5, -1, -1):
            month_start = (timezone.now() - timedelta(days=i*30)).replace(day=1)
            month_end = (month_start + timedelta(days=31)).replace(day=1) - timedelta(days=1)
            
            month_total = Invoice.objects.filter(
                intervention__vehicle__client=client,  # CORRIGÉ
                invoice_date__range=[month_start, month_end]
            ).aggregate(total=Sum('total'))['total'] or 0
            
            monthly_invoices.append({
                'month': month_start.strftime('%b %Y'),
                'total': float(month_total)
            })
        
        context = {
            'invoices': invoices,
            'total_paid': total_paid,
            'total_pending': total_pending,
            'total_overdue': total_overdue,
            'total_invoices': invoices.count(),
            'status_labels': json.dumps(status_labels),
            'status_data': json.dumps(status_data),
            'status_colors': json.dumps(status_colors),
            'monthly_invoices': json.dumps(monthly_invoices),  # JSON pour JavaScript
        }
        
        return render(request, 'client/invoices/list.html', context)
        
    except Exception as e:
        messages.error(request, f"Erreur lors du chargement des factures: {str(e)}")
        return redirect('client_dashboard')

@login_required
def client_invoice_detail(request, invoice_id):
    """Détails d'une facture spécifique"""
    try:
        client = request.user.client_profile
        invoice = get_object_or_404(Invoice, id=invoice_id)
        
        # CORRIGÉ : intervention.vehicle.client au lieu de vehicle.owner
        if invoice.intervention.vehicle.client != client:
            messages.error(request, "Vous n'avez pas accès à cette facture.")
            return redirect('client_invoices_list')
        
        # Récupérer les lignes de la facture
        try:
            invoice_items = invoice.items.all()
        except:
            invoice_items = []
        
        # Calculer le nombre de jours de retard
        days_overdue = 0
        if invoice.payment_status == 'PENDING' and invoice.due_date:
            if invoice.due_date < timezone.now().date():
                days_overdue = (timezone.now().date() - invoice.due_date).days
        
        # Calculer la TVA
        tva_rate = invoice.tax_rate / 100  # Utiliser le taux de la facture
        total_ht = invoice.total / (1 + tva_rate)
        tva_amount = invoice.total - total_ht
        
        context = {
            'invoice': invoice,
            'invoice_items': invoice_items,
            'days_overdue': days_overdue,
            'total_ht': round(total_ht, 2),
            'tva_amount': round(tva_amount, 2),
            'tva_rate': invoice.tax_rate,
        }
        
        return render(request, 'client/invoices/detail.html', context)
        
    except Exception as e:
        messages.error(request, f"Facture non trouvée: {str(e)}")
        return redirect('client_invoices_list')

@login_required
def client_invoice_pdf(request, invoice_id):
    """Génère un PDF de la facture (version simplifiée)"""
    try:
        client = request.user.client_profile
        invoice = get_object_or_404(Invoice, id=invoice_id)
        
        # CORRIGÉ : intervention.vehicle.client au lieu de vehicle.owner
        if invoice.intervention.vehicle.client != client:
            return HttpResponseForbidden("Accès non autorisé")
        
        # Pour l'instant, retourner une page HTML téléchargeable
        try:
            invoice_items = invoice.items.all()
        except:
            invoice_items = []
        
        context = {
            'invoice': invoice,
            'invoice_items': invoice_items,
            'client': client,
        }
        
        response = render(request, 'client/invoices/pdf.html', context)
        response['Content-Disposition'] = f'attachment; filename="facture_{invoice.invoice_number}.html"'
        return response
        
    except Exception as e:
        messages.error(request, f"Erreur lors de la génération du PDF: {str(e)}")
        return redirect('client_invoice_detail', invoice_id=invoice_id)

@login_required
def client_invoice_statistics(request):
    """Retourne des statistiques JSON pour les graphiques AJAX"""
    try:
        client = request.user.client_profile
        
        # Factures par mois (12 derniers mois)
        monthly_data = []
        for i in range(11, -1, -1):
            month_start = (timezone.now() - timedelta(days=i*30)).replace(day=1)
            month_end = (month_start + timedelta(days=31)).replace(day=1) - timedelta(days=1)
            
            paid = Invoice.objects.filter(
                intervention__vehicle__client=client,  # CORRIGÉ
                invoice_date__range=[month_start, month_end],
                payment_status='PAID'
            ).aggregate(total=Sum('total'))['total'] or 0
            
            pending = Invoice.objects.filter(
                intervention__vehicle__client=client,  # CORRIGÉ
                invoice_date__range=[month_start, month_end],
                payment_status='PENDING'
            ).aggregate(total=Sum('total'))['total'] or 0
            
            monthly_data.append({
                'month': month_start.strftime('%b'),
                'paid': float(paid),
                'pending': float(pending)
            })
        
        # Dépenses par véhicule
        vehicle_expenses = []
        for vehicle in client.vehicles.all():
            # CORRIGÉ : intervention__vehicle= au lieu de vehicle=
            total = Invoice.objects.filter(
                intervention__vehicle=vehicle
            ).aggregate(total=Sum('total'))['total'] or 0
            
            if total > 0:
                vehicle_expenses.append({
                    # CORRIGÉ : marque/modele au lieu de brand/model
                    'vehicle': f"{vehicle.marque} {vehicle.modele}",
                    'total': float(total)
                })
        
        return JsonResponse({
            'monthly_data': monthly_data,
            'vehicle_expenses': vehicle_expenses,
            'success': True
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })