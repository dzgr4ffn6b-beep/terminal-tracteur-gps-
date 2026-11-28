#!/usr/bin/env bash
set -euo pipefail

IFACE="${1:-can0}"

ip link set "$IFACE" down 2>/dev/null || true
ip link set "$IFACE" type can bitrate 250000
ip link set "$IFACE" up
ip -details link show "$IFACE"
