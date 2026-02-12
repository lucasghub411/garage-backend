from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Authentification
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    
    # Dashboards
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('client/dashboard/', views.client_dashboard, name='client_dashboard'),
    
    # Clients (admin)
    path('admin/clients/', views.admin_clients_list, name='admin_clients_list'),
    
    # Véhicules (client)
    path('client/vehicles/', views.client_vehicles_list, name='client_vehicles_list'),
    path('client/vehicles/<int:vehicle_id>/', views.client_vehicle_detail, name='client_vehicle_detail'),
    
    # Rendez-vous (client)
    path('client/appointments/', views.client_appointments_list, name='client_appointments_list'),
    path('client/appointments/create/', views.client_appointment_create, name='client_appointment_create'),
    path('client/appointments/<int:appointment_id>/', views.client_appointment_detail, name='client_appointment_detail'),
    path('client/appointments/<int:appointment_id>/cancel/', views.client_appointment_cancel, name='client_appointment_cancel'),
    
    # Factures (client)
    path('client/invoices/', views.client_invoices_list, name='client_invoices_list'),
    path('client/invoices/<int:invoice_id>/', views.client_invoice_detail, name='client_invoice_detail'),
    path('client/invoices/<int:invoice_id>/pdf/', views.client_invoice_pdf, name='client_invoice_pdf'),
    path('client/invoices/statistics/', views.client_invoice_statistics, name='client_invoice_statistics'),
    
    # Nous ajouterons les autres URLs au fur et à mesure
]