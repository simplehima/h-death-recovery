#!/usr/bin/env bash
# Register a recovery update zip with the A55X OTA platform under the a55x-recovery device name.
# Needs the platform publish-link.sh (point PUBLISH_LINK at it; it has the site URL baked in).
# Usage: API_TOKEN=xxx ./publish-recovery.sh update.zip https://host/update.zip 2.4 "hdeath-2.4" stable "Changelog text"
set -euo pipefail
: "${PUBLISH_LINK:=$(dirname "$0")/publish-link.sh}"
[ -x "$PUBLISH_LINK" ] || { echo "Set PUBLISH_LINK to the platform's publish-link.sh" >&2; exit 1; }
FILE="${1:?update zip}"; LINK="${2:?direct download url}"; VERSION="${3:?version}"; BUILD="${4:?build id}"
CHANNEL="${5:-stable}"; LOG="${6:-}"
DEVICE=a55x-recovery "$PUBLISH_LINK" "$FILE" "$LINK" "$VERSION" "$BUILD" full "$CHANNEL" "$LOG"
