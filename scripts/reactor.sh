#!/usr/bin/env bash
# discord-reaction-pulse — Discord API wrapper
#
# Usage:
#   ./reactor.sh add    <channel_id> <message_id> <emoji>
#   ./reactor.sh remove <channel_id> <message_id> <emoji>
#
# Honours these env vars:
#   PULSE_DRY_RUN       if "true", logs the call and returns 0 without curl
#
# Exit codes:
#   0   success (or dry-run)
#   2   missing argument
#   5   openclaw cli failed

set -eu

cmd="${1:-}"
channel_id="${2:-}"
message_id="${3:-}"
emoji="${4:-}"

if [ -z "$cmd" ] || [ -z "$channel_id" ] || [ -z "$message_id" ] || [ -z "$emoji" ]; then
    echo "usage: reactor.sh <add|remove> <channel_id> <message_id> <emoji>" >&2
    exit 2
fi

dry_run="${PULSE_DRY_RUN:-false}"

case "$cmd" in
    add|remove) ;;
    *)
        echo "reactor.sh: unknown command '$cmd' (expected add|remove)" >&2
        exit 2
        ;;
esac

if [ "$dry_run" = "true" ]; then
    printf 'DRY_RUN reactor %s %s %s emoji=%s\n' \
        "$cmd" "$channel_id" "$message_id" "$emoji"
    exit 0
fi

if ! command -v openclaw >/dev/null 2>&1; then
    echo "reactor.sh: openclaw CLI is not installed or not in PATH" >&2
    exit 4
fi

if [ "$cmd" = "remove" ]; then
    openclaw message react --channel discord --target "$channel_id" --message-id "$message_id" --emoji "$emoji" --remove >/dev/null 2>&1 || exit 5
else
    openclaw message react --channel discord --target "$channel_id" --message-id "$message_id" --emoji "$emoji" >/dev/null 2>&1 || exit 5
fi

exit 0
