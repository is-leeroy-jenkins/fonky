
## Skittles — Agent Skills

Skittles is Fonky's integrated collection of reusable
[Agent Skills](https://agentskills.io/specification). Each directory is a
skill bundle containing `__init__.py`, `SKILL.md`, and `references/providers.md`.
Each skill exposes its native Python interface from its own package initializer. The modules reuse Fonky's registry and fetchers; they do not
copy provider implementations or require a CLI.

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
configured explicitly. The source directories retain hyphenated Agent Skills names. Setuptools maps them to
underscore-named Python packages in the installed distribution, preserving the existing imports.
Each installed skill contains its own `SKILL.md` and provider notes, available through
`importlib.resources.files( 'fonky.skittles.legislative_research' )` (or the corresponding skill package).
The existing hyphenated discovery paths under `importlib.resources.files( 'fonky.skittles' )`
are also retained for Markdown instructions and provider references. The wheel contains one
Python implementation per skill; its Markdown resources are included at both paths to preserve
existing discovery and native package access.

## Native tool calling

Each profile has its own importable Python package. Import its `create_registry`
function to select authorized tools, export schemas, and execute them directly.
The shared `fonky.skittles.create_registry(skill, names)` interface is also retained.

| Skill | Native Python package |
| --- | --- |
| Demographic Analysis | `fonky.skittles.demographic_analysis` |
| Environmental Analysis | `fonky.skittles.environmental_analysis` |
| Geospatial Research | `fonky.skittles.geospatial_research` |
| Legislative Research | `fonky.skittles.legislative_research` |
| Meteorological Analysis | `fonky.skittles.meteorological_analysis` |
| Scientific Research | `fonky.skittles.scientific_research` |


```python
from fonky.skittles.legislative_research import create_registry

# The trusted host chooses the authorized subset.
registry = create_registry( [ 'congress_get_bill' ] )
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
