#!/usr/bin/env bash
# Submit a HeyGen Avatar 6 photo-mode request and poll until it finishes. Requires curl and jq.
# Usage: avatar.sh PHOTO_URL AUDIO_URL [endpoint]
#   endpoint: heygen-avatar-6 (default) or heygen-avatar-6-turbo
set -euo pipefail
: "${MUAPI_API_KEY:?Set MUAPI_API_KEY first}"
PHOTO="${1:?Usage: avatar.sh PHOTO_URL AUDIO_URL [endpoint]}"
AUDIO="${2:?Usage: avatar.sh PHOTO_URL AUDIO_URL [endpoint]}"
ENDPOINT="${3:-heygen-avatar-6}"
BASE="https://api.muapi.ai/api/v1"

REQUEST_ID=$(curl -sS -X POST "$BASE/$ENDPOINT" \
  -H "x-api-key: $MUAPI_API_KEY" -H "Content-Type: application/json" \
  -d "$(jq -n --arg i "$PHOTO" --arg a "$AUDIO" '{images_list:[$i], audio_url:$a, resolution:"1080p"}')" | jq -r .request_id)
echo "request_id: $REQUEST_ID" >&2

while true; do
  RESULT=$(curl -sS "$BASE/predictions/$REQUEST_ID/result" -H "x-api-key: $MUAPI_API_KEY")
  STATUS=$(echo "$RESULT" | jq -r .status)
  case "$STATUS" in
    completed) echo "$RESULT" | jq -r '.outputs[0]'; exit 0 ;;
    failed) echo "$RESULT" | jq . >&2; exit 1 ;;
  esac
  sleep 3
done
