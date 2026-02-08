# Dockerfile for Stripe Subscription Sync
# Use with frappe_docker for production deployments

FROM frappe/bench:latest

LABEL maintainer="Alfred J Newman <AlfredJNewman@icloud.com>"
LABEL description="Stripe Subscription Sync for ERPNext"
LABEL version="1.0.0"

# Set working directory
WORKDIR /home/frappe/frappe-bench

# Copy app source
COPY --chown=frappe:frappe . /home/frappe/frappe-bench/apps/stripe_subscription_sync

# Install Python dependencies
RUN cd apps/stripe_subscription_sync && pip install -e .

# Environment variables (override at runtime)
ENV STRIPE_API_KEY=""
ENV STRIPE_WEBHOOK_SECRET=""

# Expose port (if running standalone dev server)
EXPOSE 8000

# Default command
CMD ["bench", "start"]
