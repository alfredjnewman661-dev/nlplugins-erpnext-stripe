"""
Sync operations for Stripe Subscription Sync

Handles ERPNext → Stripe sync (opposite direction from webhooks)
"""

import frappe
from frappe import _
import stripe


def create_stripe_customer(customer_name):
    """
    Create a Stripe customer from an ERPNext customer.
    Called when a new ERPNext customer is created with auto-sync enabled.
    """
    settings = get_settings()
    if not settings or not settings.enabled:
        return
    
    stripe.api_key = settings.api_key
    
    customer = frappe.get_doc("Customer", customer_name)
    
    # Check if already linked
    if frappe.db.exists("Stripe Customer", {"erpnext_customer": customer_name}):
        return
    
    try:
        # Create in Stripe
        stripe_customer = stripe.Customer.create(
            name=customer.customer_name,
            email=customer.email_id or None,
            metadata={
                "erpnext_customer": customer_name,
                "source": "erpnext"
            }
        )
        
        # Create link record
        doc = frappe.new_doc("Stripe Customer")
        doc.stripe_customer_id = stripe_customer.id
        doc.erpnext_customer = customer_name
        doc.email = customer.email_id or ""
        doc.name_on_stripe = customer.customer_name
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        
        log_sync("Customer", "Success", f"Created Stripe customer {stripe_customer.id} for {customer_name}")
        
    except stripe.error.StripeError as e:
        log_sync("Customer", "Failed", f"Failed to create Stripe customer for {customer_name}: {e}")
        frappe.log_error(f"Stripe customer creation failed: {e}", "Stripe Subscription Sync")


def update_stripe_customer(customer_name, stripe_customer_id):
    """
    Update a Stripe customer from ERPNext customer changes.
    """
    settings = get_settings()
    if not settings or not settings.enabled:
        return
    
    stripe.api_key = settings.api_key
    
    customer = frappe.get_doc("Customer", customer_name)
    
    try:
        stripe.Customer.modify(
            stripe_customer_id,
            name=customer.customer_name,
            email=customer.email_id or None,
        )
        
        log_sync("Customer", "Success", f"Updated Stripe customer {stripe_customer_id}")
        
    except stripe.error.StripeError as e:
        log_sync("Customer", "Failed", f"Failed to update Stripe customer {stripe_customer_id}: {e}")


def get_settings():
    """Get Stripe Settings singleton."""
    try:
        return frappe.get_cached_doc("Stripe Settings", "Stripe Settings")
    except frappe.DoesNotExistError:
        return None


def log_sync(category, status, message):
    """Log sync operation."""
    try:
        doc = frappe.new_doc("Stripe Sync Log")
        doc.category = category
        doc.status = status
        doc.message = message[:500] if message else ""
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
    except Exception:
        pass
