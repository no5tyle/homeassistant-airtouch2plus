"""Constants for the airtouch2plus integration."""

DOMAIN = "airtouch2plus"

# The AirTouch 2+ integration is push-based: the gateway only sends status
# updates over the socket when something changes. In practice, changes made
# from other controllers (wall panel, official app) are not always pushed
# reliably, leaving Home Assistant's cached state stale. To compensate, we
# periodically re-request full status as a safety net.
POLL_INTERVAL_SECONDS = 30
