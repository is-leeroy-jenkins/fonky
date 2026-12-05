# Environmental Analysis 

AirNow accepts ZIP code or latitude/longitude and a `distance` argument. FIRMS area retrieval requires `source`; use a verified sensor name and a bounded `area_coordinates` string instead of the default worldwide area. EONET supports event category, status, date, bounding box, and limit filters. OpenAQ latest requires `location_id`. EPA table retrieval requires `table_name`. USGS monitoring and latest-value methods accept monitoring-location identifiers and parameter codes. The historical weather call requires `location` and an ISO `date`.

Official sources: [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/), [NASA EONET](https://eonet.gsfc.nasa.gov/), [AirNow API](https://docs.airnowapi.org/), [OpenAQ](https://docs.openaq.org/), [EPA Envirofacts](https://www.epa.gov/enviro/envirofacts-data-service-api), [USGS Water Data](https://api.waterdata.usgs.gov/).

## Execution contract

Use the authorized registry's `to_openai_responses()` or corresponding native
schema export to inspect the installed Fonky method's current argument schema. Actual provider
responses and availability depend on the selected service and credentials.
The current Registry emits non-strict provider declarations; the execution
boundary validates arguments before invoking the provider. Record any
provider-specific result limits, pagination, timestamps, and missing fields.
