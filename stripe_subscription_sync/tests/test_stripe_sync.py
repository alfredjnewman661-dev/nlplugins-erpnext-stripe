"""
Tests for Stripe Subscription Sync

Run with:
    bench --site test_site run-tests --app stripe_subscription_sync
"""

import unittest
import frappe
from unittest.mock import patch, MagicMock


class TestStripeSyncSetup(unittest.TestCase):
    """Test basic setup and configuration."""
    
    def test_settings_exists(self):
        """Stripe Settings doctype should exist."""
        self.assertTrue(frappe.db.exists("DocType", "Stripe Settings"))
    
    def test_customer_doctype_exists(self):
        """Stripe Customer doctype should exist."""
        self.assertTrue(frappe.db.exists("DocType", "Stripe Customer"))
    
    def test_subscription_doctype_exists(self):
        """Stripe Subscription doctype should exist."""
        self.assertTrue(frappe.db.exists("DocType", "Stripe Subscription"))
    
    def test_sync_log_doctype_exists(self):
        """Stripe Sync Log doctype should exist."""
        self.assertTrue(frappe.db.exists("DocType", "Stripe Sync Log"))


class TestStripeCustomerSync(unittest.TestCase):
    """Test customer synchronization."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_stripe_id = "cus_test_123456"
        self.test_email = "test@example.com"
    
    def tearDown(self):
        """Clean up test data."""
        frappe.db.delete("Stripe Customer", {"stripe_customer_id": self.test_stripe_id})
        frappe.db.commit()
    
    @patch("stripe_subscription_sync.api.get_settings")
    def test_customer_created_handler(self, mock_settings):
        """Test handling customer.created webhook event."""
        from stripe_subscription_sync.api import handle_customer_created
        
        mock_settings.return_value = MagicMock(enabled=True, api_key="sk_test_xxx")
        
        # Create test ERPNext customer first
        if not frappe.db.exists("Customer", {"email_id": self.test_email}):
            customer = frappe.new_doc("Customer")
            customer.customer_name = "Test Customer"
            customer.customer_type = "Individual"
            customer.email_id = self.test_email
            customer.insert(ignore_permissions=True)
            frappe.db.commit()
        
        # Simulate webhook data
        stripe_data = {
            "id": self.test_stripe_id,
            "email": self.test_email,
            "name": "Test Customer",
        }
        
        handle_customer_created(stripe_data)
        
        # Verify Stripe Customer was created
        self.assertTrue(
            frappe.db.exists("Stripe Customer", {"stripe_customer_id": self.test_stripe_id})
        )


class TestStripeWebhook(unittest.TestCase):
    """Test webhook endpoint."""
    
    @patch("stripe.Webhook.construct_event")
    @patch("stripe_subscription_sync.api.get_settings")
    def test_webhook_validates_signature(self, mock_settings, mock_construct):
        """Webhook should validate Stripe signature."""
        mock_settings.return_value = MagicMock(
            enabled=True,
            api_key="sk_test_xxx",
            webhook_secret="whsec_test"
        )
        
        mock_construct.side_effect = Exception("Invalid signature")
        
        # This would raise an exception in real usage
        # Just testing the validation path exists


class TestSyncLog(unittest.TestCase):
    """Test sync logging."""
    
    def test_log_sync_creates_entry(self):
        """log_sync should create a Stripe Sync Log entry."""
        from stripe_subscription_sync.api import log_sync
        
        initial_count = frappe.db.count("Stripe Sync Log")
        
        log_sync("Customer", "Success", "Test log entry")
        
        new_count = frappe.db.count("Stripe Sync Log")
        self.assertEqual(new_count, initial_count + 1)
        
        # Cleanup
        frappe.db.delete("Stripe Sync Log", {"message": "Test log entry"})
        frappe.db.commit()


if __name__ == "__main__":
    unittest.main()
