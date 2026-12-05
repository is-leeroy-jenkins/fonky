# Meteorological Analysis provider notes

Open-Meteo current/hourly/daily calls accept `lat`, `long`, and `zone`; hourly and daily methods also accept `forecast_days` and `past_days`. Historical weather accepts `location`, ISO `date` (converted to a Python date by Registry), `zone`, and `count`. Google Weather current and alerts accept `address`, with language and timeout options; current also supports `units_system`. Do not send current-weather parameters to a historical-weather tool.

Official sources: [Open-Meteo forecast documentation](https://open-meteo.com/en/docs), [Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), [Google Weather API](https://developers.google.com/maps/documentation/weather).

## Execution contract

Use the authorized registry's `to_openai_responses()` or corresponding native
schema export to inspect the installed Fonky method's current argument schema. Actual provider
responses and availability depend on the selected service and credentials.
The current Registry emits non-strict provider declarations; the execution
boundary validates arguments before invoking the provider. Record any
provider-specific result limits, pagination, timestamps, and missing fields.
