"""
API endpoints for Stripe Subscription Sync

Includes webhook handler and manual sync methods.
"""

import json
import frappe
from frappe import _
import stripe


@frappe.whitelist(allow_guest=True)
def webhook():
    """
    Stripe webhook endpoint.
    
    POST /api/method/stripe_subscription_sync.api.webhook
    
    Handles all Stripe webhook events for subscription management.
    """
    # Get raw payload and signature
    payload = frappe.request.get_data(as_text=True)
    sig_header = frappe.request.headers.get("Stripe-Signature", "")
    
    settings = get_settings()
    if not settings or not settings.enabled:
        frappe.throw(_("Stripe integration is not enabled"), frappe.PermissionError)
    
    # Verify webhook signature
    try:
        stripe.api_key = settings.api_key
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.webhook_secret
        )
    except ValueError as e:
        log_sync("Webhook", "Failed", f"Invalid payload: {e}")
        frappe.throw(_("Invalid payload"), frappe.ValidationError)
    except stripe.error.SignatureVerificationError as e:
        log_sync("Webhook", "Failed", f"Invalid signature: {e}")
        frappe.throw(_("Invalid signature"), frappe.AuthenticationError)
    
    # Route to appropriate handler
    event_type = event["type"]
    event_data = event["data"]["object"]
    
    handlers = {
        "customer.created": handle_customer_created,
        "customer.updated": handle_customer_updated,
        "customer.deleted": handle_customer_deleted,
        "customer.subscription.created": handle_subscription_created,
        "customer.subscription.updated": handle_subscription_updated,
        "customer.subscription.deleted": handle_subscription_deleted,
        "invoice.paid": handle_invoice_paid,
        "invoice.payment_failed": handle_invoice_payment_failed,
        "invoice.finalized": handle_invoice_finalized,
    }
    
    handler = handlers.get(event_type)
    if handler:
        try:
            handler(event_data)
            log_sync("Webhook", "Success", f"Processed {event_type}: {event_data.get('id')}")
        except Exception as e:
            log_sync("Webhook", "Failed", f"Error processing {event_type}: {e}")
            frappe.log_error(f"Stripe webhook error: {e}", "Stripe Subscription Sync")
            raise
    else:
        log_sync("Webhook", "Ignored", f"Unhandled event type: {event_type}")
    
    return {"status": "ok"}


# =============================================================================
# Customer Handlers
# =============================================================================

def handle_customer_created(data):
    """Handle customer.created event."""
    stripe_id = data["id"]
    email = data.get("email", "")
    name = data.get("name", "") or email
    
    # Check if already exists
    if frappe.db.exists("Stripe Customer", {"stripe_customer_id": stripe_id}):
        return
    
    # Find or create ERPNext customer
    erpnext_customer = find_or_create_customer(email, name, data)
    
    # Create Stripe Customer link
    doc = frappe.new_doc("Stripe Customer")
    doc.stripe_customer_id = stripe_id
    doc.erpnext_customer = erpnext_customer
    doc.email = email
    doc.name_on_stripe = name
    doc.raw_data = json.dumps(data, indent=2)
    doc.insert(ignore_permissions=True)
    frappe.db.commit()


def handle_customer_updated(data):
    """Handle customer.updated event."""
    stripe_id = data["id"]
    
    stripe_customer = frappe.db.get_value(
        "Stripe Customer",
        {"stripe_customer_id": stripe_id},
        "name"
    )
    
    if stripe_customer:
        doc = frappe.get_doc("Stripe Customer", stripe_customer)
        doc.email = data.get("email", doc.email)
        doc.name_on_stripe = data.get("name", doc.name_on_stripe)
        doc.raw_data = json.dumps(data, indent=2)
        doc.save(ignore_permissions=True)
        frappe.db.commit()


def handle_customer_deleted(data):
    """Handle customer.deleted event."""
    stripe_id = data["id"]
    
    stripe_customer = frappe.db.get_value(
        "Stripe Customer",
        {"stripe_customer_id": stripe_id},
        "name"
    )
    
    if stripe_customer:
        doc = frappe.get_doc("Stripe Customer", stripe_customer)
        doc.status = "Deleted"
        doc.save(ignore_permissions=True)
        frappe.db.commit()


# =============================================================================
# Subscription Handlers
# =============================================================================

def handle_subscription_created(data):
    """Handle customer.subscription.created event."""
    create_or_update_subscription(data)


def handle_subscription_updated(data):
    """Handle customer.subscription.updated event."""
    create_or_update_subscription(data)


def handle_subscription_deleted(data):
    """Handle customer.subscription.deleted event."""
    stripe_id = data["id"]
    
    sub_name = frappe.db.get_value(
        "Stripe Subscription",
        {"stripe_subscription_id": stripe_id},
        "name"
    )
    
    if sub_name:
        doc = frappe.get_doc("Stripe Subscription", sub_name)
        doc.status = "Canceled"
        doc.canceled_at = frappe.utils.now()
        doc.save(ignore_permissions=True)
        frappe.db.commit()


def create_or_update_subscription(data):
    """Create or update a Stripe Subscription record."""
    stripe_id = data["id"]
    customer_id = data["customer"]
    status = data["status"]
    
    # Map Stripe status to our status
    status_map = {
        "active": "Active",
        "past_due": "Past Due",
        "canceled": "Canceled",
        "unpaid": "Unpaid",
        "trialing": "Trialing",
        "incomplete": "Incomplete",
        "incomplete_expired": "Expired",
        "paused": "Paused",
    }
    mapped_status = status_map.get(status, "Unknown")
    
    # Get plan info
    items = data.get("items", {}).get("data", [])
    plan_name = ""
    amount = 0
    currency = "USD"
    interval = "month"
    
    if items:
        item = items[0]
        plan = item.get("plan", {}) or item.get("price", {})
        plan_name = plan.get("nickname") or plan.get("id", "")
        amount = (plan.get("amount", 0) or plan.get("unit_amount", 0)) / 100
        currency = plan.get("currency", "usd").upper()
        interval = plan.get("interval", "month")
    
    # Find linked Stripe Customer
    stripe_customer = frappe.db.get_value(
        "Stripe Customer",
        {"stripe_customer_id": customer_id},
        "name"
    )
    
    existing = frappe.db.get_value(
        "Stripe Subscription",
        {"stripe_subscription_id": stripe_id},
        "name"
    )
    
    if existing:
        doc = frappe.get_doc("Stripe Subscription", existing)
    else:
        doc = frappe.new_doc("Stripe Subscription")
        doc.stripe_subscription_id = stripe_id
    
    doc.stripe_customer = stripe_customer
    doc.status = mapped_status
    doc.plan_name = plan_name
    doc.amount = amount
    doc.currency = currency
    doc.billing_interval = interval
    doc.current_period_start = frappe.utils.get_datetime(
        frappe.utils.datetime.datetime.fromtimestamp(data.get("current_period_start", 0))
    ) if data.get("current_period_start") else None
    doc.current_period_end = frappe.utils.get_datetime(
        frappe.utils.datetime.datetime.fromtimestamp(data.get("current_period_end", 0))
    ) if data.get("current_period_end") else None
    doc.raw_data = json.dumps(data, indent=2)
    
    doc.save(ignore_permissions=True)
    frappe.db.commit()


# =============================================================================
# Invoice Handlers
# =============================================================================

def handle_invoice_paid(data):
    """Handle invoice.paid event - create ERPNext Sales Invoice."""
    create_sales_invoice(data)


def handle_invoice_payment_failed(data):
    """Handle invoice.payment_failed event."""
    log_sync(
        "Invoice", 
        "Warning", 
        f"Payment failed for invoice {data.get('id')}: {data.get('customer')}"
    )
    # Optionally send notification
    settings = get_settings()
    if settings.get("notify_on_payment_failure"):
        frappe.sendmail(
            recipients=[settings.notification_email],
            subject=f"Stripe Payment Failed - {data.get('customer_email', 'Unknown')}",
            message=f"Payment failed for invoice {data.get('id')}. Amount: {data.get('amount_due', 0) / 100} {data.get('currency', 'USD').upper()}",
        )


def handle_invoice_finalized(data):
    """Handle invoice.finalized event."""
    # Log for tracking
    log_sync("Invoice", "Info", f"Invoice finalized: {data.get('id')}")


def create_sales_invoice(stripe_invoice):
    """Create ERPNext Sales Invoice from Stripe invoice."""
    settings = get_settings()
    
    invoice_id = stripe_invoice["id"]
    customer_id = stripe_invoice["customer"]
    
    # Check if already imported
    if frappe.db.exists("Sales Invoice", {"stripe_invoice_id": invoice_id}):
        return
    
    # Get ERPNext customer
    stripe_customer = frappe.db.get_value(
        "Stripe Customer",
        {"stripe_customer_id": customer_id},
        ["name", "erpnext_customer"],
        as_dict=True
    )
    
    if not stripe_customer or not stripe_customer.erpnext_customer:
        log_sync("Invoice", "Warning", f"No ERPNext customer found for {customer_id}")
        return
    
    # Build invoice items
    items = []
    for line in stripe_invoice.get("lines", {}).get("data", []):
        description = line.get("description") or line.get("plan", {}).get("nickname", "Subscription")
        amount = line.get("amount", 0) / 100
        
        items.append({
            "item_code": settings.default_item or "Subscription",
            "item_name": description,
            "description": description,
            "qty": line.get("quantity", 1),
            "rate": amount / max(line.get("quantity", 1), 1),
            "amount": amount,
        })
    
    if not items:
        return
    
    # Create Sales Invoice
    doc = frappe.new_doc("Sales Invoice")
    doc.customer = stripe_customer.erpnext_customer
    doc.company = settings.company or frappe.defaults.get_user_default("Company")
    doc.due_date = frappe.utils.add_days(frappe.utils.today(), 30)
    doc.stripe_invoice_id = invoice_id
    doc.set("items", items)
    
    # Set taxes if configured
    if settings.default_tax_template:
        doc.taxes_and_charges = settings.default_tax_template
    
    try:
        doc.insert(ignore_permissions=True)
        
        # Auto-submit if configured and paid
        if settings.auto_submit_invoices and stripe_invoice.get("status") == "paid":
            doc.submit()
        
        frappe.db.commit()
        log_sync("Invoice", "Success", f"Created Sales Invoice {doc.name} from {invoice_id}")
    except Exception as e:
        log_sync("Invoice", "Failed", f"Error creating invoice: {e}")
        frappe.log_error(f"Stripe invoice creation error: {e}", "Stripe Subscription Sync")


# =============================================================================
# Manual Sync Methods
# =============================================================================

@frappe.whitelist()
def sync_customers():
    """
    Sync all customers from Stripe.
    
    Returns count of synced customers.
    """
    frappe.only_for("System Manager")
    
    settings = get_settings()
    if not settings or not settings.enabled:
        frappe.throw(_("Stripe integration is not enabled"))
    
    stripe.api_key = settings.api_key
    
    count = 0
    starting_after = None
    
    while True:
        params = {"limit": 100}
        if starting_after:
            params["starting_after"] = starting_after
        
        customers = stripe.Customer.list(**params)
        
        for customer in customers.data:
            try:
                handle_customer_created(customer.to_dict())
                count += 1
            except Exception as e:
                log_sync("Customer", "Failed", f"Error syncing {customer.id}: {e}")
        
        if not customers.has_more:
            break
        
        starting_after = customers.data[-1].id
    
    log_sync("Customer", "Success", f"Synced {count} customers from Stripe")
    return {"synced": count}


@frappe.whitelist()
def sync_subscriptions():
    """
    Sync all active subscriptions from Stripe.
    
    Returns count of synced subscriptions.
    """
    frappe.only_for("System Manager")
    
    settings = get_settings()
    if not settings or not settings.enabled:
        frappe.throw(_("Stripe integration is not enabled"))
    
    stripe.api_key = settings.api_key
    
    count = 0
    starting_after = None
    
    while True:
        params = {"limit": 100, "status": "all"}
        if starting_after:
            params["starting_after"] = starting_after
        
        subscriptions = stripe.Subscription.list(**params)
        
        for sub in subscriptions.data:
            try:
                create_or_update_subscription(sub.to_dict())
                count += 1
            except Exception as e:
                log_sync("Subscription", "Failed", f"Error syncing {sub.id}: {e}")
        
        if not subscriptions.has_more:
            break
        
        starting_after = subscriptions.data[-1].id
    
    log_sync("Subscription", "Success", f"Synced {count} subscriptions from Stripe")
    return {"synced": count}


@frappe.whitelist()
def sync_customer(stripe_customer_id):
    """Sync a single customer by Stripe ID."""
    frappe.only_for("System Manager")
    
    settings = get_settings()
    if not settings or not settings.enabled:
        frappe.throw(_("Stripe integration is not enabled"))
    
    stripe.api_key = settings.api_key
    customer = stripe.Customer.retrieve(stripe_customer_id)
    handle_customer_created(customer.to_dict())
    
    return {"status": "ok"}


# =============================================================================
# Helpers
# =============================================================================

def get_settings():
    """Get Stripe Settings singleton."""
    try:
        return frappe.get_cached_doc("Stripe Settings", "Stripe Settings")
    except frappe.DoesNotExistError:
        return None


def find_or_create_customer(email, name, stripe_data):
    """Find existing ERPNext customer by email or create new one."""
    # Try to find by email
    if email:
        existing = frappe.db.get_value("Customer", {"email_id": email}, "name")
        if existing:
            return existing
    
    # Create new customer
    settings = get_settings()
    
    doc = frappe.new_doc("Customer")
    doc.customer_name = name or email or f"Stripe Customer {stripe_data['id'][-8:]}"
    doc.customer_type = "Individual"
    doc.customer_group = settings.default_customer_group or "Individual"
    doc.territory = settings.default_territory or "All Territories"
    
    if email:
        doc.email_id = email
    
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    
    return doc.name


def log_sync(category, status, message):
    """Log sync operation to Stripe Sync Log."""
    try:
        doc = frappe.new_doc("Stripe Sync Log")
        doc.category = category
        doc.status = status
        doc.message = message[:500] if message else ""
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
    except Exception:
        # Don't fail on logging errors
        pass
