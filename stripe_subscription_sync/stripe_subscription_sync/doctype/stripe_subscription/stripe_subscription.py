"""
Stripe Subscription doctype controller
"""

import frappe
from frappe.model.document import Document


class StripeSubscription(Document):
    def validate(self):
        pass
    
    def get_erpnext_customer(self):
        """Get the linked ERPNext customer."""
        if self.stripe_customer:
            return frappe.db.get_value(
                "Stripe Customer",
                self.stripe_customer,
                "erpnext_customer"
            )
        return None
    
    def get_invoices(self):
        """Get all invoices linked to this subscription."""
        erpnext_customer = self.get_erpnext_customer()
        if not erpnext_customer:
            return []
        
        return frappe.get_all(
            "Sales Invoice",
            filters={
                "customer": erpnext_customer,
                "stripe_invoice_id": ("is", "set")
            },
            fields=["name", "posting_date", "grand_total", "status"]
        )
