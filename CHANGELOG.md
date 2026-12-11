# Changelog

This project follows [Semantic Versioning](https://semver.org/) and the
[Keep a Changelog](https://keepachangelog.com/) format.

## [1.2.1] - 2026-12-11

### Fixed
- Entity IDs of "+" products are now unique and readable (`sensor.tank_ono_diesel_plus` instead of `sensor.tank_ono_diesel_2`). Only newly created entities are affected.

## [1.2.0] - 2026-12-11

### Added
- Currency selection (CZK, EUR or both) in the setup and options dialogs.
- Brand images (`icon.png`, `logo.png`) for the HACS store and Home Assistant UI.
- German and Czech frontend translations.
- `mdi:gas-station` icon for all price sensors.

### Changed
- If only one currency is selected, the currency suffix is omitted from the entity name.
- Sensor names are generated in code; the `entity` block was removed from the translations.
- Updated the outdated `en.json` to match `strings.json`.

## [1.1.1]

- Initial published version (polling interval in whole hours, product selection).
