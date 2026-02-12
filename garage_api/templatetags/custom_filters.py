# Crée ce fichier : garage_api/templatetags/custom_filters.py

from django import template

register = template.Library()

@register.filter
def filter_by_statut(factures, statut):
    """Filtre les factures par statut"""
    return [f for f in factures if f.statut == statut]

@register.filter
def filter_by_date(rendezvous, date):
    """Filtre les rendez-vous par date"""
    from datetime import date as date_type
    if isinstance(date, date_type):
        return [r for r in rendezvous if r.date_heure.date() == date]
    return []

@register.filter
def sum_montant_ttc(factures):
    """Calcule la somme des montants TTC"""
    return sum(f.montant_ttc for f in factures if f.montant_ttc)

@register.filter
def floatformat_currency(value):
    """Formatte un montant avec 2 décimales et le symbole €"""
    if value is None:
        return "0,00 €"
    return f"{value:,.2f} €".replace(",", " ").replace(".", ",").replace(" ", ".")