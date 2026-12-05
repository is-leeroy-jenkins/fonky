
## Skittles — Agent Skills

Skittles is Fonky's integrated collection of reusable
[Agent Skills](https://agentskills.io/specification). Each directory is a
skill bundle with a `SKILL.md` and provider notes. The bundles reuse the installed Fonky package and do not
copy provider implementations.

## Skill collection

| Skill | Purpose | Registered operations |
| --- | --- | ---: |
| [Legislative Research](legislative-research.md) | government research | 10 |
| [Environmental Analysis](environmental-analysis.md) | environment research | 13 |
| [Meteorological Analysis](meteorological-analysis.md) | weather research | 6 |
| [Geospatial Research](geospatial-research.md) | geospatial research | 6 |
| [Scientific Research](scientific-research.md) | science research | 7 |
| [Demographic Analysis](demographic-analysis.md) | demographics research | 4 |

## Install and discover

Install the integrated Fonky distribution, or install from the Fonky checkout:

```powershell
python -m pip install -e .
```

Configure only the environment variables required by the selected provider
before importing Fonky. Point a compatible skill host at the individual
directories under the `skittles` package directory, or copy the desired complete bundle to its
configured skills location. The directory name is intentionally `skittles`;
hosts that conventionally search a directory named `skills` must be
configured explicitly. The wheel also includes the skill bundles as package
data; their installed location is available through
`importlib.resources.files( 'fonky.skittles' )`.

## Native tool calling

```python
from fonky.skittles import SKILL_TOOLS, create_registry

# The trusted host chooses the authorized subset.
registry = create_registry( 'legislative-research', [ 'congress_get_bill' ] )
tools = registry.to_openai_responses( )

result = registry.execute( name='congress_get_bill', arguments={
    'congress': 119,
    'bill_type': 'hr',
    'bill_number': 1
} )
```

Each registry starts with only the selected names. The host must retain and
use that registry for dispatch. Never auto-authorize tools based solely on
model instructions or a skill file. This is a selection boundary, not a
sandbox; trusted Python code can change its registry. Empty selections are
valid, and unknown, duplicate, or out-of-profile tools are rejected.

## License

MIT. See [LICENSE.txt](https://github.com/is-leeroy-jenkins/fonky/blob/main/LICENSE.txt).

## Maintenance

The immutable `SKILL_TOOLS` mapping defines the skill profiles and the
existing `monky.Catalog` owns tool definitions. Update both the relevant
profile and its `SKILL.md` when adding a tool. Install test dependencies with `python -m pip install -e ".[test]"`. Run
`python -m pytest tests/test_skittles.py` to check the mappings, source
contracts, execution isolation, and skill resources without live API calls.
A compatible host is required for automatic skill discovery and model tool
calling; Skittles does not implement an agent runtime or grant permissions.
