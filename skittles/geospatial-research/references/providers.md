# Geospatial Research provider notes

Forward geocoding requires `query`; reverse requires `latitude` and `longitude`; place lookup requires `place_id`. The earthquake search requires `start_date` and `end_date`, and supports latitude, longitude and maximum radius filters. NOAA station retrieval requires `station_id`. USGS monitoring-location lookup supports state/county codes and site type. Use decimal-degree coordinates and retain the provider's coordinate conventions.

Official sources: [Google Geocoding API](https://developers.google.com/maps/documentation/geocoding), [USGS earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/), [NOAA CO-OPS API](https://api.tidesandcurrents.noaa.gov/mdapi/prod/).

## Execution contract

Use the authorized registry's `to_openai_responses()` or corresponding native
schema export to inspect the installed Fonky method's current argument schema. Actual provider
responses and availability depend on the selected service and credentials.
The current Registry emits non-strict provider declarations; the execution
boundary validates arguments before invoking the provider. Record any
provider-specific result limits, pagination, timestamps, and missing fields.
