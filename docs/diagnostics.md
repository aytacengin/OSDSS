# Diagnostics and source update checks

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.ar.md)

</div>

Operation diagnostics preserve local history across restarts. The production desktop application requires installation registration and automatic diagnostic reporting to improve the system and troubleshoot service problems. GitHub source checks remain a separate action.

## Local records and retention

On Windows, logs are stored in `%LOCALAPPDATA%/OSDSS/logs`; on Linux, in `$XDG_STATE_HOME/OSDSS/logs` (default `~/.local/state/OSDSS/logs`). Each application session has up to five 1 MiB JSONL files; the latest ten sessions are retained (up to 50 MiB of journal files). The pending queue is separate and bounded to 500 events / 8 MiB.

`session_id` identifies the application session, `device_session_id` the observed connection, and `operation_id` a started operation. `timestamp` and `started_at` use ISO 8601 with the local time-zone offset; `duration_ms` measures elapsed time with a monotonic clock. Nonterminal events can also use `info` or `started`.

## Device and operation evidence

Records identify the connection session and operation, the detected model, timestamps with a time-zone offset, elapsed duration, outcome and relevant error details. Outcomes distinguish success, failed, unverified and cancelled; unverified is not success, and cancellation alone does not confirm that a device stopped.

Installed firmware means a value actually read from the connected aircraft. A selected download/package version is not evidence of what is installed. If the read is unavailable or unsuccessful, the installed version remains unknown.

The installed aggregate firmware version is read from the aircraft's formal firmware configuration during detection and before normal service operations. Read status/source/observation time are recorded separately; component versions and a flash target version are not substituted for it.

## Export and automatic reporting

Open Logs and updates to open the log folder or export the current session. Export creates a ZIP containing that session's JSONL files and `report.json` metadata; it does not overwrite an existing export. Raw service packets, serial fields and parameter values are not recorded as result payloads.

Diagnostic records minimize personal information. Serial numbers, user names, local paths and tokens are redacted according to the implemented field and pattern rules. Local exports remain available for inspection; the registered computer name and selected location are separate registration fields.

The production application uses the fixed HTTPS endpoint `https://djiservicetool.com/api/osdss/diagnostics`. After the current registration notice is accepted locally, reporting is automatic and cannot be switched off in this client. Offline reports remain in the bounded local queue and are sent when a connection is available. Manual Send pending logs is available; background delivery tries every 30 seconds and backs off for five minutes after an error. Only server-acknowledged event IDs leave the queue.

This requirement belongs to the production desktop client. The reusable `Journal()` library still defaults to an empty endpoint with sharing off; existing library settings and the receiver API contract are unchanged. Self-hosted integrations configure the library separately.

## Required usage registration

We record service activity, results and errors to improve the system and fix problems. Reports sent to djiservicetool.com include this computer’s name, selected country/city, installation ID and activity, aircraft model, observed firmware, operation start/result, time and error details.

Registration and automatic reporting are required. Complete registration and continue accepts this; you may exit instead. Offline reports wait locally for a connection. No passwords, device serials, raw packets or PCB files are sent. No GPS or IP geolocation is used.

The registration form prefills the computer name locally. Search and select a country, then a city from its offline list. Country display names follow the 12 interface languages; other location names retain the dataset’s spelling. Edit later through the registration card or Logs and updates.

The main window’s registration card shows the saved computer name, country/city and local registration status. Edit reopens the form, and saving refreshes the card. Registration complete means the current notice has been accepted locally; it is not confirmation of server delivery.

Earlier consent or a skipped registration does not count as acceptance of the new notice. Existing details are retained, but the current notice must be accepted once before service tools are available. During initial registration, Exit, X or Escape closes the application without accepting. Cancelling a later edit preserves the saved details.

The bundled snapshot contains 250 countries/territories and 155,262 selectable location records. For Türkiye, the city selector contains only the 81 provinces, without districts or neighbourhoods; labels are plain province names such as İstanbul. Other countries retain the community dataset’s city, town and district records; 26 countries/territories have no city records. Coverage is worldwide, but not every settlement is included. Computer name and country are required; a city is required when the selected country has city entries. For the 26 territories without entries, country alone is sufficient for location. Outside Türkiye, city labels include the region, with a source ID where names still overlap. Saved values use the canonical English country name and the selected location label, independently of the interface language.

An unambiguous match restores an older saved country/city. Unrecognized or ambiguous text remains visible for review; valid list selections are required before completing registration. An empty city list is shown separately from a failed dataset load.

Data by [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database), snapshot v5.2.0-export.1; country labels use Unicode CLDR 48.0.0. See [data attribution and licenses](../THIRD_PARTY_NOTICES.md).

![Offline country and city selection](../examples/reference-ui/registration-en.png)

The screenshot uses the fictional computer name “OSDSS Demo PC” and an example Türkiye/Istanbul selection; it is not a user-location record.

Registration uses a random persistent installation UUID, not a hardware fingerprint. After local acceptance, computer name, selected country/city and usage activity are sent; diagnostic reports can be associated through installation_id. Activity sends a heartbeat every 15 minutes while the application is running. If offline, service tools can run after local acceptance and delivery waits for connectivity.

The receiver source includes an admin dashboard for computer names, selected country/city, first/last seen and activity within 24 hours, plus diagnostic filters for model, installed firmware and status. Server UTC determines first_seen/last_seen. Registration records default to 90 days of retention after the last heartbeat; diagnostic events retain their separate 30-day limit. The receiver and five-language admin dashboard were deployed on 2026-12-06.

Registration details, the random UUID and accepted notice version are stored locally in `installation-registration.json` beside the log folder. The desktop client allows editing the details but has no reporting opt-out toggle. Computer name/country/city are not copied into ordinary diagnostic event fields; server views can join them by installation_id.

## Server status

The PHP receiver source targets PHP 8.1+ with PDO/pdo_sqlite and HTTPS. Self-hosted Apache installations also require mod_rewrite, .htaccess AllowOverride and forwarding of the Authorization header to PHP; verify the route and authenticated API after deployment. Only the files intended for public access belong in the web root; receiver code, private configuration and SQLite storage stay outside it. The admin dashboard keeps its bearer token in memory, not in browser persistent storage. The admin bearer token and IP-hash secret belong in private configuration. Diagnostic-event retention defaults to 30 days, with request/event limits. The production endpoint is `https://djiservicetool.com/api/osdss/diagnostics`.

Live validation on 2026-12-06 confirmed delivery of one synthetic registration and one diagnostic event, queue acknowledgement/removal, and admin API readback. No real computer name/location or aircraft data was sent; this is a server-delivery test, not hardware verification.

## cPanel receiver setup

The receiver admin panel supports English, Turkish, Simplified Chinese, Hindi and Arabic; Turkish is the default. Its language selector is separate from the 12-language desktop interface.

1. Keep the private package at `/home/ACCOUNT/osdss-diagnostics/`: `src/`, `bin/` and `config.php` copied from the example. Create the data directory with permissions `0700`; set separate random `admin_token` and `ip_hash_secret` values in private configuration.
2. Place the public files `index.php`, `.htaccess`, `admin.html`, `admin.js` and `admin.css` directly in `public_html/api/osdss/`. Do not create a `diagnostics/` subfolder: the route is `/api/osdss/diagnostics`, and the client refuses redirects.
3. Set `OSDSS_DIAGNOSTICS_CONFIG` or edit the public bootstrap’s configuration path to the private `config.php`. Configure a daily cleanup task with the command below, replacing `PHP_BINARY` and `ACCOUNT` with your hosting values.

```text
PHP_BINARY /home/ACCOUNT/osdss-diagnostics/bin/cleanup.php /home/ACCOUNT/osdss-diagnostics/config.php /home/ACCOUNT/public_html
```

The admin page is `/api/osdss/admin.html`; it requires the administrator bearer token to retrieve data. These instructions remain available for self-hosted installations.

[Receiver entry point and configuration example](../server/diagnostics/public/index.php) · [config.example.php](../server/diagnostics/config.example.php)

## GitHub source check

The GitHub check compares the available local source revision with the repository's current source revision and recent changes. It does not install an update, execute downloaded code or upload an application EXE. An unknown local revision must not be presented as current.

The source check caches results for 15 minutes. View changes on GitHub opens the source comparison or commit history; API failures remain errors, and a missing build revision is shown as unknown rather than up to date.
