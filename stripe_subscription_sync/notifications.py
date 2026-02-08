"""
Notification configuration for Stripe Subscription Sync
"""


def get_notification_config():
    """Return notification config for desk notifications."""
    return {
        "for_doctype": {
            "Stripe Subscription": {"status": ("in", ["Past Due", "Canceled"])},
            "Stripe Sync Log": {"status": "Failed"},
        },
    }
