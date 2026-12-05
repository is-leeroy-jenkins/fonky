# Legislative Research provider notes

Congress tools use integer Congress and record numbers. `congress_get_bill` requires `congress`, `bill_type`, and `bill_number`; law and report detail calls use `law_type`/`law_number` and `report_type`/`report_number`. List operations use `limit` and `offset`. GovInfo search requires `query` and uses `page_size` and `offset_mark`; package summary requires `package_id`. Collection listing requires `collection` and `start_date`. Use the returned pagination values, not guessed continuation markers.

Official sources: [Congress.gov API](https://api.congress.gov/), [GovInfo API](https://api.govinfo.gov/).

## Execution contract

Use the authorized registry's `to_openai_responses()` or corresponding native
schema export to inspect the installed Fonky method's current argument schema. Actual provider
responses and availability depend on the selected service and credentials.
The current Registry emits non-strict provider declarations; the execution
boundary validates arguments before invoking the provider. Record any
provider-specific result limits, pagination, timestamps, and missing fields.
