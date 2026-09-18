"""The airtouch2 integration."""
from __future__ import annotations

from datetime import timedelta

from airtouch2.at2plus import At2PlusClient
from airtouch2.protocol.at2plus.messages.AcStatus import AcStatusMessage
from airtouch2.protocol.at2plus.messages.GroupStatus import GroupStatusMessage

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.event import async_track_time_interval

from .const import DOMAIN, POLL_INTERVAL_SECONDS

PLATFORMS: list[Platform] = [Platform.CLIMATE, Platform.FAN]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up airtouch2 from a config entry."""

    hass.data.setdefault(DOMAIN, {})
    client = At2PlusClient(entry.data[CONF_HOST])
    if not await client.connect():
        raise ConfigEntryNotReady(
            f"Airtouch2+ client failed to connect to {entry.data[CONF_HOST]}")
    client.run()
    await client.wait_for_ac()
    if not client.aircons_by_id:
        raise ConfigEntryNotReady("No AC units were found")
    hass.data[DOMAIN][entry.entry_id] = client
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def _async_poll_status(now) -> None:
        # The gateway pushes updates on change, but doesn't reliably do so
        # for changes made by other controllers (wall panel, official app).
        # Re-requesting status periodically keeps Home Assistant in sync
        # regardless of what triggered the change.
        await client.send(GroupStatusMessage([]))
        await client.send(AcStatusMessage([]))

    entry.async_on_unload(
        async_track_time_interval(
            hass, _async_poll_status, timedelta(seconds=POLL_INTERVAL_SECONDS)
        )
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        client: At2PlusClient = hass.data[DOMAIN][entry.entry_id]
        await client.stop()
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok
