# Tank ONO – Home Assistant Integration

<p align="center">
  <img src="https://raw.githubusercontent.com/ValleBL/Tank-ONO-HACS/main/custom_components/tank_ono/brand/logo.png" alt="Tank ONO logo" width="125">
</p>

[![Validate](https://github.com/ValleBL/Tank-ONO-HACS/actions/workflows/validate.yaml/badge.svg)](https://github.com/ValleBL/Tank-ONO-HACS/actions/workflows/validate.yaml)
[![hassfest](https://github.com/ValleBL/Tank-ONO-HACS/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/ValleBL/Tank-ONO-HACS/actions/workflows/hassfest.yaml)
[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![Add repository to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=ValleBL&repository=Tank-ONO-HACS&category=integration)
[![Add integration to my Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start?domain=tank_ono)

GitHub: [ValleBL/Tank-ONO-HACS](https://github.com/ValleBL/Tank-ONO-HACS)

Home Assistant custom integration for reading fuel and product prices from the public [Tank ONO mobile price list](https://m.tank-ono.cz/cz/index.php?page=cenik).

The integration does **not** use an API. It retrieves the public HTML page and parses the listed CZK and EUR prices.

## Features

- HACS compatible custom integration
- UI setup through a config flow
- Select which products should be imported
- Change the product selection later through integration options
- Configurable polling interval from **1 to 24 hours**, in whole-hour steps
- Default polling interval: **1 hour**
- Minimum polling interval: **1 hour**; maximum: **24 hours**
- One shared HTTP request per polling cycle for all sensors
- Selectable currencies (CZK, EUR or both); the currency is omitted from the entity name if only one is selected
- Gas station icon (`mdi:gas-station`) on all sensors
- Retains the last successful coordinator data if a later refresh fails
- No API key or account required

## Crawling interval and access warning

The polling interval can be configured from **1 to 24 hours**, in whole-hour steps. The default is **1 hour** and the minimum is **1 hour**.

This integration crawls a public website rather than using an official API. Tank ONO may rate-limit or block requests from the Home Assistant server if it considers the crawling too frequent or unwanted. Such a block is outside the integration's control and may make price updates unavailable. Use a longer interval if hourly updates are not needed. Please do not bypass the configured minimum or increase the request frequency through custom modifications.

## Supported products

- Natural 95
- Natural 95+
- Natural 98
- Diesel
- Diesel+
- LPG
- AdBlue
- OM
- NM

Each selected product creates one sensor per selected currency (CZK and/or EUR). The sensor state is the numeric price and the unit indicates the currency.

<!-- ha-marketplace:exclude-start -->
## Installation via HACS

1. Open HACS.
2. Open **Integrations**.
3. Select the three-dot menu and choose **Custom repositories**.
4. Add this repository URL and select **Integration**.
5. Install **Tank ONO**.
6. Restart Home Assistant.
7. Use the button at the top of this README, or go to **Settings → Devices & services → Add integration**.
8. Search for **Tank ONO** and select the products you want.
<!-- ha-marketplace:exclude-end -->

After installation and a restart, add **Tank ONO** under **Settings → Devices & services → Add integration** and select the products you want.

## Configuration

The initial setup and the integration options provide a product multi-select list, a currency multi-select list (CZK, EUR) and a polling interval field. At least one product and one currency must be selected. The polling interval is configured in whole hours from **1 to 24** (default: **1 hour**).

To change the selection or interval later:

1. Open **Settings → Devices & services**.
2. Select **Tank ONO**.
3. Open **Configure**.
4. Change the selected products and/or polling interval and submit.

Home Assistant reloads the integration after the options are saved.

## Entities

If both currencies are selected, entity names end with the currency (e.g. `Natural 95 (CZK)`). With only one currency the suffix is omitted (e.g. `Natural 95`). The entity ID of existing entities is not renamed.

Example entity IDs (both currencies):

- `sensor.tank_ono_natural_95_czk`
- `sensor.tank_ono_natural_95_eur`
- `sensor.tank_ono_diesel_czk`
- `sensor.tank_ono_diesel_eur`

Every sensor provides `source` and `last_updated` attributes.

## Development

The HTML parser is in `custom_components/tank_ono/parser.py`. It supports both ordinary decimal strings (for example `38.90`) and split integer/superscript fragments (for example `38` + `90`).

Run the parser tests with:

```bash
python -m unittest discover -s tests -v
```

## Data source

Source: https://m.tank-ono.cz/cz/index.php?page=cenik

This integration is an independent community project and is not affiliated with Tank ONO.
