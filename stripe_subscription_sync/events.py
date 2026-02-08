"""
Document event handlers for Stripe Subscription Sync
"""

import frappe
from frappe import _


def customer_after_insert(doc, method):
    """
    Handle new ERPNext Customer creation.
    Optionally create corresponding Stripe customer if auto-sync is enabled.
    """
    settings = get_stripe_settings()
    if not settings or not settings.enabled or not settings.get("sync_customers_to_stripe"):
        return
    
    # Queue background job to create Stripe customer
    frappe.enqueue(
        "stripe_subscription_sync.sync.create_stripe_customer",
        customer_name=doc.name,
        queue="short",
    )


def customer_on_update(doc, method):
    """
    Handle ERPNext Customer update.
    Sync changes to Stripe if customer is linked.
    """
    settings = get_stripe_settings()
    if not settings or not settings.enabled:
        return
    
    # Check if customer has a Stripe link
    stripe_customer = frappe.db.get_value(
        "Stripe Customer",
        {"erpnext_customer": doc.name},
        "stripe_customer_id"
    )
    
    if stripe_customer and settings.get("sync_customers_to_stripe"):
        frappe.enqueue(
            "stripe_subscription_sync.sync.update_stripe_customer",
            customer_name=doc.name,
            stripe_customer_id=stripe_customer,
            queue="short",
        )


def invoice_on_submit(doc, method):
    """
    Handle Sales Invoice submission.
    Link to Stripe invoice if applicable.
    """
    # Check if this invoice originated from Stripe
    if doc.get("stripe_invoice_id"):
        # Already linked, no action needed
        return
    
    # Optionally create Stripe invoice for subscription customers
    # This is typically handled by Stripe directly, so we just log it
    pass


def get_stripe_settings():
    """Get Stripe Settings singleton."""
    try:
        return frappe.get_cached_doc("Stripe Settings", "Stripe Settings")
    except frappe.DoesNotExistError:
        return None
