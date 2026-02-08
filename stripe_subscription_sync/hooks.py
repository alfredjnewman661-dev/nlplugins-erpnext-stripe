"""
Frappe hooks for Stripe Subscription Sync
"""

app_name = "stripe_subscription_sync"
app_title = "Stripe Subscription Sync"
app_publisher = "Alfred J Newman"
app_description = "Bidirectional sync between Stripe Billing and ERPNext"
app_email = "AlfredJNewman@icloud.com"
app_license = "MIT"
app_version = "1.0.0"

# Required Apps
required_apps = ["frappe", "erpnext"]

# App includes
app_include_css = []
app_include_js = []

# Website includes
web_include_css = []
web_include_js = []

# Home Pages
home_page = "setup-wizard"

# Generators
website_generators = []

# Installation hooks
before_install = "stripe_subscription_sync.install.before_install"
after_install = "stripe_subscription_sync.install.after_install"
after_uninstall = "stripe_subscription_sync.install.after_uninstall"

# Permissions
permission_query_conditions = {}
has_permission = {}

# DocType events
doc_events = {
    "Customer": {
        "after_insert": "stripe_subscription_sync.events.customer_after_insert",
        "on_update": "stripe_subscription_sync.events.customer_on_update",
    },
    "Sales Invoice": {
        "on_submit": "stripe_subscription_sync.events.invoice_on_submit",
    },
}

# Scheduled Tasks
scheduler_events = {
    "hourly": [
        "stripe_subscription_sync.tasks.sync_customers_hourly",
        "stripe_subscription_sync.tasks.sync_subscriptions_hourly",
    ],
    "daily": [
        "stripe_subscription_sync.tasks.cleanup_sync_logs",
    ],
}

# Fixtures
fixtures = [
    {
        "dt": "Custom Field",
        "filters": [["module", "=", "Stripe Subscription Sync"]]
    }
]

# Desk Notifications
notification_config = "stripe_subscription_sync.notifications.get_notification_config"

# Website Route Rules
website_route_rules = []

# Whitelisted Methods (API endpoints)
# These are exposed via /api/method/stripe_subscription_sync.api.<method>

# Override standard doctype classes
override_doctype_class = {}

# Jinja template filters
jenv = {}

# Override Whitelisted Methods
override_whitelisted_methods = {}

# Fixtures auto-import
fixtures_auto_import = []
