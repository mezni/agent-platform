#!/usr/bin/env bash
set -euo pipefail

cat <<EOF2
Add these three independent values to your .env file:

JWT_SECRET=$(openssl rand -hex 32)
API_KEY_PEPPER=$(openssl rand -hex 32)
INTERNAL_SERVICE_SECRET=$(openssl rand -hex 32)
EOF2
