# Stripe Subscription Sync — Demo Walkthrough

## What It Does
Provides comprehensive bidirectional synchronization between Stripe Billing and ERPNext, automatically creating invoices, syncing customer data, and tracking subscription lifecycles. The integration eliminates manual data entry between payment processing and ERP systems while maintaining accurate financial records and subscription analytics for SaaS and recurring billing businesses.

## Key Features
• Bidirectional customer synchronization between Stripe and ERPNext with profile mapping
• Complete subscription lifecycle tracking including creation, updates, cancellations, and renewals
• Automatic ERPNext Sales Invoice creation from Stripe invoice events with proper accounting
• Real-time webhook integration for instant updates and event-driven synchronization
• Subscription metrics dashboard displaying MRR, churn rates, and customer lifetime value
• Product and item group mapping for accurate inventory and revenue categorization
• Comprehensive audit trails and sync logging for compliance and troubleshooting

## How It Works
1. Administrator installs Stripe Subscription Sync as Frappe app in ERPNext environment
2. Stripe API keys and webhook endpoints are configured in ERPNext Stripe Settings
3. Webhook endpoint is registered in Stripe Dashboard for real-time event notifications
4. Initial sync pulls existing Stripe customers and subscriptions into ERPNext
5. New Stripe events (customer creation, subscription changes, invoice payments) trigger webhooks
6. Sync engine processes webhook events and updates corresponding ERPNext records
7. Customer profiles are bidirectionally synchronized maintaining data consistency
8. Stripe invoices automatically generate ERPNext Sales Invoices with proper GL coding
9. Subscription status changes update ERPNext records and trigger business logic
10. Dashboard provides real-time metrics and subscription analytics for business intelligence

## Technical Details
- Platform: ERPNext v15+ (Frappe framework app)
- Language: Python with Stripe SDK integration
- Deployment: Docker (docker-compose up)
- Configuration: Environment variables (.env)

## Screenshots / Demo Flow
**Stripe Settings Configuration**: ERPNext Stripe Settings page showing API key configuration, webhook secret setup, and sync preferences with connection test validation.

**Webhook Configuration**: Stripe Dashboard webhook creation showing ERPNext endpoint URL and selected events for customer, subscription, and invoice synchronization.

**Customer Sync Process**: Manual sync interface showing Stripe customer import progress with matching logic to existing ERPNext customers and new customer creation.

**Customer Mapping View**: Stripe Customers doctype displaying synchronized customer records with Stripe IDs linked to corresponding ERPNext Customer records.

**Subscription Dashboard**: Stripe Subscriptions list showing active subscriptions with plan details, billing cycles, current status, and next billing dates.

**Automatic Invoice Creation**: ERPNext Sales Invoice automatically generated from Stripe invoice payment with proper customer assignment, item details, and accounting entries.

**Webhook Event Processing**: Real-time webhook processing dashboard showing incoming Stripe events, processing status, and sync operation results.

**Product Mapping Configuration**: Item Group mapping interface showing Stripe products associated with ERPNext item categories for accurate inventory classification.

**Subscription Analytics**: Metrics dashboard displaying monthly recurring revenue (MRR), customer churn rates, subscription growth trends, and customer lifetime value calculations.

**Sync Audit Log**: Comprehensive sync operation history showing timestamps, affected records, success/failure status, and detailed error messages for troubleshooting and compliance tracking.