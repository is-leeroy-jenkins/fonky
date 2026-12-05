# Demographic Analysis provider notes

Census variable lookup requires string `year` and `dataset`. Data retrieval additionally requires `fields`, a comma-separated variable list, and supports `geography_for`, `geography_in`, and `predicates`. Use provider-defined geography syntax and preserve identifiers as text. UN dataset listing and WorldPop catalog listing accept a request timeout, not an arbitrary population query.

Official sources: [Census Data API](https://www.census.gov/data/developers/data-sets.html), [UN Data](https://data.un.org/), [WorldPop](https://www.worldpop.org/).

## Execution contract

Use the authorized registry's `to_openai_responses()` or corresponding native
schema export to inspect the installed Fonky method's current argument schema. Actual provider
responses and availability depend on the selected service and credentials.
The current Registry emits non-strict provider declarations; the execution
boundary validates arguments before invoking the provider. Record any
provider-specific result limits, pagination, timestamps, and missing fields.
