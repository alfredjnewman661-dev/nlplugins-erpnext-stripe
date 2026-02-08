"""
Installation hooks for Stripe Subscription Sync
"""

import frappe


def before_install():
    """Run before app installation."""
    pass


def after_install():
    """Run after app installation."""
    # Create default Stripe Settings if not exists
    if not frappe.db.exists("Stripe Settings", "Stripe Settings"):
        doc = frappe.new_doc("Stripe Settings")
        doc.enabled = 0
        doc.auto_sync = 0
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
    
    frappe.msgprint("Stripe Subscription Sync installed. Please configure your API keys in Stripe Settings.")


def after_uninstall():
    """Run after app uninstallation."""
    # Optionally clean up settings
    pass
