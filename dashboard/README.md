# HFX VPS MANAGER Dashboard

The dashboard is a FastAPI web application.

## Current status

The dashboard currently includes:

- Login and logout API routes
- Session-based authentication helpers
- Admin account creation and listing routes
- Placeholder VPS listing endpoint
- Basic HTML templates and static assets

The VPS endpoint is not connected to LXC or the bot's VPS database yet.

## Initial admin account

After dependencies and environment configuration are complete, create the first admin account from the repository root:

```bash
python3 -m dashboard.create_admin
