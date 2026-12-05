# Scientific Research provider notes

arXiv and Wikipedia retrieval require `question`. arXiv supports `max_documents`, `full_documents`, and `include_metadata`; request a small result set unless full documents are required. NASA Open Science dataset retrieval requires `accession`. JPL close approaches requires `start_date` and `end_date`; fireballs supports `date_min` and `limit`. USGS earthquake search requires date bounds and supports magnitude and spatial filters.

Official sources: [arXiv API](https://info.arxiv.org/help/api/), [NASA Open Science Data Repository](https://osdr.nasa.gov/), [JPL Solar System Dynamics API](https://ssd-api.jpl.nasa.gov/), [USGS earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/).

## Execution contract

Use the authorized registry's `to_openai_responses()` or corresponding native
schema export to inspect the installed Fonky method's current argument schema. Actual provider
responses and availability depend on the selected service and credentials.
The current Registry emits non-strict provider declarations; the execution
boundary validates arguments before invoking the provider. Record any
provider-specific result limits, pagination, timestamps, and missing fields.
