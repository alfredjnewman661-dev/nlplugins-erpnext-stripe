> **💰 [$49 — Buy Now](https://nlplugins.lemonsqueezy.com/checkout/buy/867d9c33-a20a-401d-b3f0-c85f8174d3f3)** | **[Learn More](https://nlplugins.com/plugins/stripe-subscription-sync.html)** | **[All NL Plugins](https://nlplugins.com)**
> 
> One-time purchase · Source code included · 14-day money-back guarantee · [Terms](https://nlplugins.com/terms.html)

---

# Stripe Subscription Sync for ERPNext

> Bidirectional sync between Stripe Billing and ERPNext. Auto-create invoices, sync customers, track subscriptions.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Frappe](https://img.shields.io/badge/Frappe-15+-green)
![ERPNext](https://img.shields.io/badge/ERPNext-15+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## Features

- 🔄 **Customer Sync**: Bidirectional sync between Stripe Customers and ERPNext Customers
- 📋 **Subscription Tracking**: View all Stripe subscriptions in ERPNext
- 🧾 **Invoice Auto-Creation**: Automatically create ERPNext Sales Invoices from Stripe invoices
- 🔔 **Webhook Support**: Real-time updates via Stripe webhooks
- 📊 **Dashboard**: View subscription metrics at a glance

## Installation

### Prerequisites

- ERPNext v15 or higher
- Frappe v15 or higher
- Stripe account with API access

### Install via Bench

```bash
# Get the app
bench get-app https://github.com/yourusername/erpnext-stripe-subscription-sync

# Install on your site
bench --site your-site.local install-app stripe_subscription_sync

# Restart bench
bench restart
```

### Docker

```bash
# Build
docker build -t stripe-subscription-sync .

# Run (for development/testing)
docker run -it --rm \
  -e STRIPE_API_KEY=sk_test_xxx \
  -e STRIPE_WEBHOOK_SECRET=whsec_xxx \
  stripe-subscription-sync
```

## Configuration

### 1. Set up Stripe API Keys

Navigate to **Stripe Settings** in ERPNext and enter:

- **Stripe API Key**: Your Stripe secret key (`sk_live_xxx` or `sk_test_xxx`)
- **Stripe Publishable Key**: Your Stripe publishable key
- **Webhook Secret**: Webhook signing secret from Stripe Dashboard

### 2. Configure Webhook in Stripe

Add a webhook endpoint in your [Stripe Dashboard](https://dashboard.stripe.com/webhooks):

```
URL: https://your-erpnext-site.com/api/method/stripe_subscription_sync.api.webhook
```

Select these events:
- `customer.created`
- `customer.updated`
- `customer.deleted`
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.paid`
- `invoice.payment_failed`
- `invoice.finalized`

### 3. Map Item Groups (Optional)

Map Stripe Products to ERPNext Item Groups in Stripe Settings for automatic categorization.

## Usage

### Manual Sync

1. Go to **Stripe Settings**
2. Click **Sync Customers** to pull all Stripe customers
3. Click **Sync Subscriptions** to pull all active subscriptions

### Automatic Sync

Enable **Auto Sync** in Stripe Settings to run hourly sync jobs.

### Viewing Data

- **Stripe Customers**: Lists all synced customers with their ERPNext link
- **Stripe Subscriptions**: Shows subscription status, plan, and billing cycle
- **Stripe Sync Log**: Audit trail of all sync operations

## Doctypes

| Doctype | Description |
|---------|-------------|
| Stripe Settings | API configuration and sync settings |
| Stripe Customer | Customer mapping (Stripe ↔ ERPNext) |
| Stripe Subscription | Subscription records synced from Stripe |
| Stripe Sync Log | Sync operation logs for debugging |

## API Reference

### Webhook Endpoint

```
POST /api/method/stripe_subscription_sync.api.webhook
```

### Manual Sync Endpoints

```python
# Sync all customers
frappe.call('stripe_subscription_sync.api.sync_customers')

# Sync all subscriptions
frappe.call('stripe_subscription_sync.api.sync_subscriptions')

# Sync single customer by Stripe ID
frappe.call('stripe_subscription_sync.api.sync_customer', stripe_customer_id='cus_xxx')
```

## Development

```bash
# Clone repo
git clone https://github.com/yourusername/erpnext-stripe-subscription-sync

# Install in development mode
cd frappe-bench
bench get-app /path/to/erpnext-stripe-subscription-sync --skip-assets

# Run tests
bench --site test_site run-tests --app stripe_subscription_sync
```

## Roadmap

- [ ] Usage-based billing sync
- [ ] Subscription analytics dashboard (MRR, Churn, LTV)
- [ ] Customer portal integration
- [ ] Dunning management
- [ ] Multi-currency support
- [ ] Proration handling

## Contributing

Pull requests are welcome! Please read our contributing guidelines first.

## License

MIT License - see [LICENSE](LICENSE) file.

## Support

- 📖 [Documentation](https://github.com/yourusername/erpnext-stripe-subscription-sync/wiki)
- 💬 [Discussions](https://github.com/yourusername/erpnext-stripe-subscription-sync/discussions)
- 🐛 [Issues](https://github.com/yourusername/erpnext-stripe-subscription-sync/issues)

---

Built with ❤️ for the ERPNext community
