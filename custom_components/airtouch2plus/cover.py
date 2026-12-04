"""AirTouch 2+ zone damper covers."""

from __future__ import annotations

from airtouch2.at2plus import At2PlusClient

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .Airtouch2PlusGroupEntity import AirTouch2PlusGroupEntity
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the AirTouch 2+ zone damper entities."""
    client: At2PlusClient = hass.data[DOMAIN][config_entry.entry_id]
    entities = [
        AirTouch2PlusGroupEntity(group, config_entry.entry_id)
        for group in client.groups_by_id.values()
    ]

    if entities:
        async_add_entities(entities)
