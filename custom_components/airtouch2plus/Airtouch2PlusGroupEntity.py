"""AirTouch 2+ zone entity."""

import logging
from typing import Any, final

from airtouch2.at2plus import At2PlusGroup

from homeassistant.components.cover import (
    ATTR_POSITION,
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@final
class AirTouch2PlusGroupEntity(CoverEntity):
    """Representation of an AirTouch 2+ zone damper."""

    def __init__(self, group: At2PlusGroup, instance: str) -> None:
        """Initialize the zone damper entity."""
        self._group = group
        self._instance = instance

    #
    # Entity attributes:
    #
    _attr_should_poll: bool = False
    _attr_device_class: CoverDeviceClass = CoverDeviceClass.DAMPER
    _attr_supported_features: CoverEntityFeature = (
        CoverEntityFeature.OPEN
        | CoverEntityFeature.CLOSE
        | CoverEntityFeature.SET_POSITION
    )

    #
    # Entity overrides:
    #

    @property
    def unique_id(self) -> str:
        """Return unique ID for this device."""
        return f"at2plus_{self._instance}_group_{self._group.status.id}"

    @property
    def name(self):
        """Return the name of this group."""
        return (
            self._group.name
            if self._group.name is not None
            else f"Group {self._group.status.id}"
        )

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info for this device."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.unique_id)},
            name=self.name,
            manufacturer="Polyaire",
            model="Airtouch 2+",
        )

    async def async_added_to_hass(self) -> None:
        """Call when entity is added."""
        # Add callback for when group receives new data.
        # Removes callback on remove.
        self.async_on_remove(self._group.add_callback(self.async_write_ha_state))

    #
    # CoverEntity overrides
    #

    @property
    def is_closed(self) -> bool:
        """Return if the zone is off (damper closed)."""
        return not self._group.is_on()

    @property
    def current_cover_position(self) -> int:
        """Return how far the zone damper is open, 0 when the zone is off."""
        return self._group.status.damp if self._group.is_on() else 0

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Turn the zone on at its last damper setting."""
        await self._group.turn_on()

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Turn the zone off."""
        await self._group.turn_off()

    async def async_set_cover_position(self, **kwargs: Any) -> None:
        """Set the zone damper position; 0 turns the zone off."""
        position: int = kwargs[ATTR_POSITION]
        if position == 0:
            await self._group.turn_off()
        elif not self._group.is_on():
            await self._group.turn_on(position)
        else:
            await self._group.set_damp(position)
