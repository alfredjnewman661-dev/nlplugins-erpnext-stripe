"""
Scheduled tasks for Stripe Subscription Sync
"""

import frappe
from frappe import _


def sync_customers_hourly():
    """
    Hourly sync of Stripe customers.
    Only runs if auto_sync is enabled in settings.
    """
    settings = get_settings()
    if not settings or not settings.enabled or not settings.auto_sync:
        return
    
    try:
        from stripe_subscription_sync.api import sync_customers
        # Use internal call to bypass permission check
        frappe.set_user("Administrator")
        sync_customers()
    except Exception as e:
        frappe.log_error(f"Hourly customer sync failed: {e}", "Stripe Subscription Sync")
    finally:
        frappe.set_user("Guest")


def sync_subscriptions_hourly():
    """
    Hourly sync of Stripe subscriptions.
    Only runs if auto_sync is enabled in settings.
    """
    settings = get_settings()
    if not settings or not settings.enabled or not settings.auto_sync:
        return
    
    try:
        from stripe_subscription_sync.api import sync_subscriptions
        frappe.set_user("Administrator")
        sync_subscriptions()
    except Exception as e:
        frappe.log_error(f"Hourly subscription sync failed: {e}", "Stripe Subscription Sync")
    finally:
        frappe.set_user("Guest")


def cleanup_sync_logs():
    """
    Daily cleanup of old sync logs.
    Keeps logs for the configured retention period (default 30 days).
    """
    settings = get_settings()
    retention_days = settings.log_retention_days if settings else 30
    
    if retention_days <= 0:
        return
    
    cutoff = frappe.utils.add_days(frappe.utils.today(), -retention_days)
    
    try:
        frappe.db.delete(
            "Stripe Sync Log",
            {"creation": ("<", cutoff)}
        )
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"Sync log cleanup failed: {e}", "Stripe Subscription Sync")


def get_settings():
    """Get Stripe Settings singleton."""
    try:
        return frappe.get_cached_doc("Stripe Settings", "Stripe Settings")
    except frappe.DoesNotExistError:
        return None
