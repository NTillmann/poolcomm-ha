# Home Assistant PoolComm Integration

Custom component for [Home Assistant](https://www.home-assistant.io/) to integrate [Hayward PoolComm](https://www.poolcomm.com) pool controllers.

## Features

- **Sensors**: pH level, ORP (chlorine effectiveness)
- **Binary Sensors**: Tank low warnings, overfeed alerts, flow status, service requests
- **Auto-discovery**: Finds all pool units on your account
- **Polling**: Updates every 15 minutes (matching PoolComm's hourly data)

## Installation

### HACS (Recommended)

1. Add this repository to HACS as a custom repository
2. Install "PoolComm" from HACS
3. Restart Home Assistant
4. Add the integration via Settings → Integrations → Add → PoolComm

### Manual

1. Copy `custom_components/poolcomm` to your `config/custom_components/` directory
2. Restart Home Assistant
3. Add the integration via Settings → Integrations → Add → PoolComm

## Configuration

1. Go to Settings → Integrations
2. Click "+ Add Integration"
3. Search for "PoolComm"
4. Enter your PoolComm username and password
5. If you have multiple pools, select which one to add

## Entities

### Sensors

| Entity | Description | Unit |
|--------|-------------|------|
| `sensor.pool_ph` | Current pH level | - |
| `sensor.pool_orp` | ORP (sanitizer effectiveness) | mV |

### Binary Sensors

| Entity | Description |
|--------|-------------|
| `binary_sensor.pool_ph_tank_low` | pH chemical tank needs refill |
| `binary_sensor.pool_orp_tank_low` | ORP chemical tank needs refill |
| `binary_sensor.pool_ph_overfeed` | pH overfeed condition |
| `binary_sensor.pool_orp_overfeed` | ORP overfeed condition |
| `binary_sensor.pool_no_flow` | No water flow detected |
| `binary_sensor.pool_service_request` | Service requested |
| `binary_sensor.pool_warning` | Any warning active |
| `binary_sensor.pool_any_issue` | Any issue (aggregated) |

## Example Automations

### Alert on Low Chemical Tanks

```yaml
automation:
  - alias: "Pool Chemical Tank Low Alert"
    trigger:
      - platform: state
        entity_id:
          - binary_sensor.pool_ph_tank_low
          - binary_sensor.pool_orp_tank_low
        to: "on"
    action:
      - service: notify.mobile_app
        data:
          title: "Pool Alert"
          message: "{{ trigger.to_state.name }} - check chemical levels"
```

### Dashboard Card

```yaml
type: entities
title: Pool Status
entities:
  - entity: sensor.pool_ph
  - entity: sensor.pool_orp
  - entity: binary_sensor.pool_any_issue
```

## Dependencies

This integration requires the [poolcomm](https://github.com/ntillmann/poolcomm) Python library.

## License

MIT
