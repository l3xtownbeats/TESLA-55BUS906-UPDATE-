#!/usr/bin/env sh
set -eu
cat >&2 <<'EOF'
BLOCKED: com.android.dynsystem is a protected Android Dynamic System Updates component.
This legacy helper is intentionally disabled for TESLA S906 LITE MAX.
Do not disable or remove this package: update/recovery dependencies have not been
proven absent. No ADB command was executed and no device state was changed.
EOF
exit 2
