"""
Stripe Customer doctype controller
"""

import frappe
from frappe.model.document import Document


class StripeCustomer(Document):
    def validate(self):
        # Ensure unique mapping
        existing = frappe.db.get_value(
            "Stripe Customer",
            {
                "stripe_customer_id": self.stripe_customer_id,
                "name": ("!=", self.name)
            }
        )
        if existing:
            frappe.throw(f"Stripe Customer {self.stripe_customer_id} is already linked to {existing}")
    
    def get_subscriptions(self):
        """Get all subscriptions for this customer."""
        return frappe.get_all(
            "Stripe Subscription",
            filters={"stripe_customer": self.name},
            fields=["name", "stripe_subscription_id", "status", "plan_name", "amount", "currency"]
        )
