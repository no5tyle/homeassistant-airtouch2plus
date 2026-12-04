# Airtouch 2+ integration

_Component to integrate with Polyaire Airtouch 2+._

Utilizes [airtouch2-python](https://github.com/nathanvdh/airtouch2-python)

**This component will set up the following platforms.**

Platform | Description
-- | --
`climate` | Control temperature, mode, fan speed
`cover` | Zone dampers: open/close a zone and set its damper position (%)

## Installation

1. Click install.
1. In the HA UI go to "Configuration" -> "Integrations" click "+" and search for "airtouch2plus".
1. Enter the host address (IP) of the Airtouch 2+ system

## Upgrading from zones as fans
Zones used to be `fan` entities. They are now `cover` entities with the `damper` device class, so their entity IDs change from `fan.<zone>` to `cover.<zone>`. Update any automations, scripts and dashboards that used the old fan entities; the old entities are removed automatically.
