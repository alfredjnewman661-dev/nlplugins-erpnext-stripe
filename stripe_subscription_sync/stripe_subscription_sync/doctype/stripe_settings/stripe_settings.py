"""
Stripe Settings doctype controller
"""

import frappe
from frappe.model.document import Document
from frappe import _


class StripeSettings(Document):
    def validate(self):
        if self.enabled and not self.api_key:
            frappe.throw(_("Stripe API Key is required when integration is enabled"))
    
    @frappe.whitelist()
    def sync_customers_btn(self):
        """Button handler for manual customer sync."""
        from stripe_subscription_sync.api import sync_customers
        result = sync_customers()
        frappe.msgprint(_("Synced {0} customers from Stripe").format(result.get("synced", 0)))
    
    @frappe.whitelist()
    def sync_subscriptions_btn(self):
        """Button handler for manual subscription sync."""
        from stripe_subscription_sync.api import sync_subscriptions
        result = sync_subscriptions()
        frappe.msgprint(_("Synced {0} subscriptions from Stripe").format(result.get("synced", 0)))
