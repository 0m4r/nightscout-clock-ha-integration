# Changelog

## [0.1.0-beta.8] - 2026-12-18

<!-- Release notes generated using configuration in .github/release.yml at 5e958738ae42130f3615f50a081d1fd3f42185cb -->



**Full Changelog**: https://github.com/0m4r/nightscout-clock-ha-integration/compare/v0.1.0-beta.7...v0.1.0-beta.8

## [0.1.0-beta.7] - 2026-11-19

<!-- Release notes generated using configuration in .github/release.yml at 822cc5781a9f8c812a5e37224278cf77774bc1c5 -->



**Full Changelog**: https://github.com/0m4r/nightscout-clock-ha-integration/compare/v0.1.0-beta.6...v0.1.0-beta.7

## [0.1.0-beta.6] - 2026-11-13

<!-- Release notes generated using configuration in .github/release.yml at 5f897e4a76522a004fd987f839359a9c44a493a1 -->



**Full Changelog**: https://github.com/0m4r/nightscout-clock-ha-integration/compare/v0.1.0-beta.5...v0.1.0-beta.6

## [0.1.0-beta.5] - 2026-11-13

<!-- Release notes generated using configuration in .github/release.yml at 59ab3457fc9dae2de8b124502fc821e77659951e -->



**Full Changelog**: https://github.com/0m4r/nightscout-clock-ha-integration/compare/v0.1.0-beta.4...v0.1.0-beta.5

## [0.1.0-beta.4] - 2026-11-13

<!-- Release notes generated using configuration in .github/release.yml at 101caf20cb262e76ec108f1a1db62365e0d6e338 -->



**Full Changelog**: https://github.com/0m4r/nightscout-clock-ha-integration/compare/v0.1.0-beta.3...v0.1.0-beta.4

## [0.1.0-beta.3] - Unreleased

### Added

- Face select entity listing the active faces from `api/faces`; choosing a face temporarily switches the clock via `POST /api/face`
- Next face / Previous face buttons for navigating the active faces
- `text.clock_name_setting` text entity for setting the clock name
- API client methods for the Medtronic CareLink source: `carelink_signin`, `carelink_callback`, `carelink_code`, `carelink_status`, `carelink_signout`
- API client methods for firmware updates: `start_firmware_update`, `get_firmware_update_status`, `upload_firmware`, `get_previous_firmware`, `restore_previous_firmware`
- API client method `delete_glucose_entries` to clear all API-source glucose readings
- `_request` now supports `data` (multipart/form-data), `extra_headers`, and `params` for query strings

### Changed

- Restored `Platform.TEXT` to `PLATFORMS` so the clock name text entity is set up
- Restored `CONFIG_SCHEMA` to `cv.config_entry_only_config_schema(DOMAIN)` so YAML setup is properly rejected with a log message

## [0.1.0-beta.2] - 2026-11-04

<!-- Release notes generated using configuration in .github/release.yml at 8dadc389d7b97a74654ae528e9efcdc7feda45a4 -->

**Full Changelog**: https://github.com/0m4r/nightscout-clock-ha-integration/compare/v0.1.0-beta.1...v0.1.0-beta.2
