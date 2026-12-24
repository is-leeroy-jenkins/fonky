###### fonky

![Fonky project](resources/images/fonky-project.png)

[![Documentation](https://img.shields.io/badge/docs-GitHub%20Pages-0078FC?style=for-the-badge&logo=github)](https://is-leeroy-jenkins.github.io/fonky/)


<p align="center">
  <a href="#purpose">Purpose</a> &nbsp;|&nbsp;
  <a href="#workflows">Workflows</a> &nbsp;|&nbsp;
  <a href="#local-automation">Tools</a> &nbsp;|&nbsp;
  <a href="#skittles">Skills</a> &nbsp;|&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;|&nbsp;
  <a href="#research">Research</a> &nbsp;|&nbsp;
  <a href="#provider-integrations">Integrations</a> &nbsp;|&nbsp;
  <a href="#getting-started">Getting Started</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a>
</p>

---

<a id="purpose"></a>

## :dart: Purpose

Fonky is a Python library that connects artificial intelligence, public information services, documents, and local computer applications. It gives an AI Agent reusable tools for obtaining information, preparing it for analysis, and carrying out practical, ad-hoc tasks.

An AI model can interpret a request and formulate an answer, but it cannot automatically access every database, website, document, or desktop application. Fonky supplies the operations that allow a connected application to retrieve that information or perform a permitted action. The application chooses which tools are available, and the underlying Fonky implementation carries out the requested work.

| Audience | Practical use |
| --- | --- |
| Researchers | Locate scientific publications, congressional records, environmental observations, and public datasets. |
| Analysts | Retrieve structured data, prepare documents, search text, and query local databases. |
| Office professionals | Read and update Excel workbooks, create Word documents and presentations, and prepare Outlook drafts. |
| AI application developers | Give assistants selected, reusable capabilities without implementing the same integration for each AI provider. |

Fonky is a software library for use in Python programs, notebooks, automation pipelines, and compatible AI-agent hosts.

## 🔒 Set-up


<details>
    <summary><strong>Data Sources</strong></summary>

  - [API keys](resources/API-Setup.md) - sign up
  - [Environment](resources/environments.md) - setting environment variables

</details>

Over 200+ tools functions retrieve data from over 40 public, open-source APIs like Google, arXiv, USGS, NASA, NOAA, EPA, CDC, OpenSky, and many more.

<a id="workflows"></a>

## :arrows_counterclockwise: Workflows

![Fonky workflows and Skittles agent skills — dark infographic](resources/images/fonky-workflows-dark.svg)

<details>
    <summary><strong>Research and information retrieval</strong></summary>


A research application identifies a question, selects an appropriate information service, and calls a Fonky retrieval tool. The tool translates the request into the service's supported format, retrieves the response, and returns records or documents for examination.

**Example:** Find congressional legislation, retrieve the relevant bill or report, and use its status and source identifiers to prepare a research summary.

</details>

<details>
    <summary><strong>Document analysis and semantic search</strong></summary>


Fonky loads source material from a document or storage service, extracts its usable content, and prepares the text for analysis. Processing tools can clean the content, divide it into smaller passages, and convert passages into numeric representations that allow comparison by meaning rather than exact wording.

**Example:** Load a collection of PDF reports, divide their text into passages, locate sections relevant to a financial question, and pass the matching material to an AI assistant for review.

</details>

<details>
    <summary><strong>Local office and data automation</strong></summary>


The host application selects local tools, configures the allowed workspace, and enables the permissions needed for a task. Fonky opens the relevant file or database, performs the selected operation, and returns the result. One-call AI tools manage their own opening and closing of supported files.

**Example:** Read values from an Excel workbook, calculate a percentage, and create a Word report within the approved workspace.

</details>

<details>
    <summary><strong>AI tool execution — from request to response</strong></summary>

### AI tool execution

![Provider-native tool execution workflow](resources/diagrams/fonky-workflow.svg)

1. A person submits a question or task to an application.
2. The application supplies the AI model with descriptions of the tools it is allowed to request.
3. The model requests an appropriate tool and supplies its arguments.
4. The host or agent framework invokes the matching Fonky operation.
5. Fonky retrieves information or performs the selected task.
6. The application returns the result to the model in the format required by its AI provider.

The model selects a tool; the connected application executes it. Registering a tool does not grant unrestricted access to a computer or an external service.

[Provider workflow image](resources/images/fonky-workflow.png)

</details>

<a id="architecture"></a>

## :building_construction: Architecture

![Fonky architecture and provider integration layers](resources/diagrams/fonky-architecture.svg)

Fonky separates the work performed by a tool from the interface used by an AI model to request it. The same implementation can be used directly from Python or through any supported provider adapter.

<details>
    <summary><strong>Core application components</strong></summary>

### Core application components

| Component | What it does | How it works |
| --- | --- | --- |
| [fetchers.py](fetchers.py) | Retrieves information from external services. | Connects to provider APIs and search services, submits queries, and returns their results. |
| [loaders.py](loaders.py) | Opens and reads information from files and other sources. | Uses format-specific readers to extract content from documents, spreadsheets, cloud storage, mail, and other supported sources. |
| [scrapers.py](scrapers.py) | Extracts useful information from websites. | Retrieves HTML and identifies selected structures such as text, links, tables, and other page content. |
| [processors.py](processors.py) | Prepares information for analysis and AI use. | Cleans text, splits it into passages, identifies linguistic features, and supports numeric text representations and semantic search. |
| [loco.py](loco.py) | Performs local computer, document, and database operations. | Uses Python libraries or supported Windows desktop interfaces; its `Tools` class provides selected one-call AI operations. |
| [monky.py](monky.py) | Organizes and selects available tools. | Maintains a catalog of operations and a task-specific registry that controls which operations can be dispatched. |
| [skittles/](skittles/README.md) | Supplies source-only reusable research skills. | Kept outside the Fonky wheel; can share Fonky's installed registry through the source checkout. |
| [models.py](models.py) | Defines common information structures. | Represents documents, messages, locations, forecasts, tool descriptions, and results consistently across workflows. |
| [config.py](config.py) | Supplies settings and credentials. | Reads configuration used by the relevant information service or provider integration. |
| [boogr.py](boogr.py) | Records operational failures. | Wraps exceptions with diagnostic context and supports SQLite-backed error logging. |
| Provider packages | Connect Fonky to AI platforms. | Present the shared operations using each provider's tool declaration and execution conventions. |

</details>

<details>
    <summary><strong>Class map and package organization</strong></summary>

### Class map

![Fonky class map](resources/images/fonky-classmap.png)

A class groups related operations and the information needed to perform them. For example, the local Excel class manages a workbook, while the legislative and weather fetchers manage requests to their respective information services.

### Package organization

```text
fonky/
├── __init__.py             Package metadata
├── fetchers.py             External information retrieval
├── loaders.py              Document and data loading
├── scrapers.py             Web extraction
├── processors.py           Text and data preparation
├── loco.py                 Local automation and AI tools
├── monky.py                Tool catalog and registry
├── models.py               Shared information structures
├── config.py               Configuration
├── boogr.py                Errors and logging
├── skittles/               Source-only domain Agent Skills (not in Fonky wheel)
├── gpt/                    OpenAI integration
├── claude/                 Anthropic integration
├── gemini/                 Google ADK integration
├── grok/                   xAI integration
├── mistral/                Mistral integration
├── langchain/              LangChain integration
├── resources/              Diagrams and user resources
├── docs/                   Documentation source
└── tests/                  Automated tests
```

[Architecture reference](docs/architecture.md) · [Original architecture illustration](resources/images/fonky-architecture.png)

</details>

<a id="research"></a>

## :mag_right: Research

The retrieval layer connects an application to public and commercial information sources. Each operation uses the selected service's request format and credentials where required. Results may include documents, observations, metadata, or structured records.

<details>
    <summary><strong>Research and reference</strong></summary>

### Research and reference

Search scholarly material, reference sources, news, archived content, government records, and authorized Google Drive documents. Fonky submits the requested search or lookup to services including arXiv, Wikipedia, Grokipedia, Google search, news providers, Congress.gov, GovInfo, and the Internet Archive.

Returned records and documents can be examined by an analyst or supplied to an AI assistant. Search results and summaries do not replace examination of the original evidence.

[Research and reference tools](docs/user-guide/research-reference.md)

</details>

<details>
    <summary><strong>Environment and weather</strong></summary>

### Environment and weather

Retrieve weather conditions, forecasts, historical weather, climate information, air quality, water observations, earthquakes, wildfires, natural events, ultraviolet exposure, and environmental records.

The retrieval operations use the relevant location, date, monitoring identifier, or search criteria to request information from services such as Google Weather, OpenWeather, AirNow, EPA, USGS, NOAA, NASA, OpenAQ, and PurpleAir. Analysts can compare results using matching units, observation times, and geographic coverage.

[Environment and weather tools](docs/user-guide/environment-weather.md)

</details>

<details>
    <summary><strong>Geospatial information</strong></summary>

### Geospatial information

Resolve addresses to coordinates, identify locations from coordinates, validate addresses, request directions, and obtain maps or geographically referenced datasets.

Fonky sends address, coordinate, or map-service requests through the appropriate geospatial provider, including Google Maps and USGS services. Returned location information can support mapping, geographic verification, and spatial analysis.

[Geospatial tools](docs/user-guide/geospatial.md)

</details>

<details>
    <summary><strong>Astronomy, space, and aviation</strong></summary>

### Astronomy, space, and aviation

Access celestial-navigation information, astronomical catalogs, satellite observations, near-Earth objects, space weather, star maps, and aircraft observations.

Provider-specific fetchers submit the requested coordinates, time intervals, catalog identifiers, or search parameters to the corresponding services, including the U.S. Naval Observatory, NASA resources, astronomical query services, and OpenSky.

[Astronomy and space tools](docs/user-guide/astronomy-space.md)

</details>

<details>
    <summary><strong>Health and scientific information</strong></summary>

### Health and scientific information

Retrieve public health indicators, health datasets, population-health statistics, and biomedical research literature. Fonky connects to sources including HealthData.gov, WHO, CDC WONDER, and PubMed using the query or dataset identifiers required by each service.

These operations support research and evidence collection; they do not provide clinical diagnoses or establish scientific conclusions on their own.

[Health and science tools](docs/user-guide/health-science.md)

</details>

<details>
    <summary><strong>Demographics and public data</strong></summary>

### Demographics and public data

Discover Census variables, retrieve statistical records, explore public-data portals, and identify United Nations and WorldPop datasets.

Fonky submits dataset, year, variable, geography, and other applicable filters to the appropriate service. Returned observations should be distinguished from catalog descriptions and compared using compatible geographic boundaries and reference periods.

[Demographics and public data tools](docs/user-guide/demographics-public-data.md)

</details>

## :file_folder: Document and data loading

<details>
    <summary><strong>Documents, spreadsheets, and structured files</strong></summary>

### Documents, spreadsheets, and structured files

Loading converts stored information into content that can be consumed by software and AI applications. Fonky selects a reader appropriate to the file format.

| Source | Information extracted |
| --- | --- |
| PDF | Text and supported document content through PDF reading or loading operations. |
| Word and PowerPoint | Document text and presentation content. |
| Excel and CSV | Tabular information from worksheets and delimited files. |
| Text, Markdown, HTML | Text and supported document structures. |
| JSON and XML | Structured records and fields. |
| Jupyter notebooks | Notebook content for programmatic examination. |

The loading layer differs from local automation: loading primarily retrieves content for analysis, while local automation can create or modify supported files.

[Document and file tools](docs/user-guide/documents-files.md) · [Loading guide](docs/user-guide/loading.md)

</details>

<details>
    <summary><strong>Cloud storage, email, and remote documents</strong></summary>

### Cloud storage, email, and remote documents

Fonky can load authorized content from Google Drive, OneDrive, Google Cloud Storage, Amazon S3, Outlook and email sources, SharePoint-related sources, GitHub, and supported web resources. Google Speech-to-Text loading is also available for applicable audio workflows.

The selected loader authenticates using the application's configured credentials, identifies the requested file, folder, or resource, and returns its supported content. Access is limited by the permissions of the connected account or service.

[Cloud and storage tools](docs/user-guide/cloud-storage.md) · [Web retrieval and loading](docs/user-guide/web-retrieval-loading.md)

</details>

## :globe_with_meridians: Web extraction

<details>
    <summary><strong>Page extraction and bounded crawling</strong></summary>

### Page extraction and bounded crawling

A website contains both information and presentation markup. Fonky's web extraction tools retrieve pages and isolate useful structures such as paragraphs, tables, and links. Crawling tools can follow links within the scope and limits selected by the caller.

For example, an analyst can extract a table from a public website instead of manually copying its rows. The extracted content can then be processed or passed to an AI assistant. Website access restrictions, available page content, and service terms still apply.

[Web extraction guide](docs/user-guide/web-extraction.md) · [Web scraping guide](docs/user-guide/web-scraping.md)

</details>

## :brain: Text processing and analysis

<details>
    <summary><strong>Text preparation and natural language processing</strong></summary>

### Text preparation and natural language processing

Natural language processing (NLP) makes written material easier for software to analyze. Fonky provides operations for:

| Operation | Practical purpose |
| --- | --- |
| Cleaning and normalization | Remove selected markup, unwanted fragments, or inconsistent whitespace. |
| Tokenization | Divide text into words or sentences. |
| Stemming and lemmatization | Reduce related word forms to a common representation. |
| Named-entity recognition | Identify references to people, organizations, places, and other supported entity categories. |
| Part-of-speech tagging | Identify grammatical roles within text. |
| Chunking | Divide larger documents into manageable passages. |
| Vocabulary and frequency analysis | Count and organize terms for quantitative text analysis. |

The processing module uses established text-processing libraries and caller-selected operations. The appropriate transformations depend on the information that must be preserved.

[Processing and NLP tools](docs/user-guide/processing-nlp.md)

</details>

<details>
    <summary><strong>Embeddings and semantic search</strong></summary>

### Embeddings and semantic search

An embedding is a numeric representation of text. Passages that express similar meanings can be compared even when they use different vocabulary.

Fonky provides tools to create vectors, encode sentences, and search candidate text by semantic similarity using a selected model. These operations can help a retrieval-augmented generation workflow identify useful source passages before an AI assistant formulates its response.

Fonky supplies retrieval and preparation operations; an application is responsible for selecting sources, managing any persistent search index, and deciding how retrieved passages are used.

[Processing guide](docs/user-guide/processing.md)

</details>

<a id="skittles"></a>

## :candy: Skittles — Agent Skills

Skittles is a separate, source-only collection of six reusable research skills based on the [Agent Skills specification](https://agentskills.io/specification). A skill combines a description of a research task, a recommended procedure, provider-specific guidance, and a defined collection of available tools.

The Fonky wheel does not contain Skittles. The skill files and native Python packages remain in the repository under `skittles/`; they use Fonky's shared registry and fetchers when loaded from source. The six profiles contain 43 distinct registered tools; some tools are shared across profiles.

### Install Fonky and use Skittles from source

Fonky by itself is installed from PyPI:

```powershell
python -m pip install fonky
```

To use the Skittles Python packages with that installation, clone this repository and add the checkout's parent directory to `PYTHONPATH` from the checkout root. Fonky extends its package path so source-only `fonky.skittles` modules can load beside the installed Fonky package.

```powershell
$env:PYTHONPATH = (Split-Path -Parent (Get-Location).Path)
```

On macOS or Linux, from the checkout root:

```bash
export PYTHONPATH="$(dirname "$PWD")${PYTHONPATH:+:$PYTHONPATH}"
```

To give a compatible skill host Skittles without importing its Python registry, point the host at the individual directories under `skittles/`.

| Skill | Registered operations | Purpose |
| --- | ---: | --- |
| Legislative Research | 10 | Congressional legislation, laws, reports, and official publications |
| Environmental Analysis | 13 | Environmental monitoring, air and water observations, natural events |
| Meteorological Analysis | 6 | Weather observations, forecasts, alerts, and history |
| Geospatial Research | 6 | Location verification and spatially referenced records |
| Scientific Research | 7 | Literature, scientific datasets, and physical observations |
| Demographic Analysis | 4 | Census statistics and population dataset discovery |

<details>
    <summary><strong>Legislative Research</strong></summary>

### Legislative Research

Identify bills, laws, congressional reports, and official publications. The skill directs the application to establish the Congress, record type, date range, and relevant identifiers before retrieving specific records through Congress.gov and GovInfo. It distinguishes legislative actions from enacted law and publication metadata from full statutory text.

[Skill instructions](skittles/legislative_research/SKILL.md) · [Provider guidance](skittles/legislative_research/references/providers.md)

</details>

<details>
    <summary><strong>Environmental Analysis</strong></summary>

### Environmental Analysis

Examine air quality, fires, natural events, environmental facilities, ultraviolet exposure, and water observations. The skill selects relevant NASA, EPA, AirNow, OpenAQ, USGS, and historical weather operations, then guides comparison by location, time, and measurement units.

[Skill instructions](skittles/environmental_analysis/SKILL.md) · [Provider guidance](skittles/environmental_analysis/references/providers.md)

</details>

<details>
    <summary><strong>Meteorological Analysis</strong></summary>

### Meteorological Analysis

Distinguish current conditions, forecasts, historical data, and weather alerts. The skill establishes the location, time zone, date, and forecast horizon before requesting the appropriate weather information and interpreting its coverage.

[Skill instructions](skittles/meteorological_analysis/SKILL.md) · [Provider guidance](skittles/meteorological_analysis/references/providers.md)

</details>

<details>
    <summary><strong>Geospatial Research</strong></summary>

### Geospatial Research

Verify locations and discover spatially referenced observations. The skill uses geocoding, reverse geocoding, place identifiers, earthquake records, water-monitoring locations, and NOAA station metadata. It encourages preservation of source coordinates and identification of approximate or ambiguous locations.

[Skill instructions](skittles/geospatial_research/SKILL.md) · [Provider guidance](skittles/geospatial_research/references/providers.md)

</details>

<details>
    <summary><strong>Scientific Research</strong></summary>

### Scientific Research

Discover scholarly publications and scientific datasets, and retrieve relevant observations. The skill uses arXiv, Wikipedia for orientation, NASA open science metadata, near-Earth object and fireball records, and USGS earthquake information. It distinguishes preprints from peer-reviewed work and dataset metadata from measured observations.

[Skill instructions](skittles/scientific_research/SKILL.md) · [Provider guidance](skittles/scientific_research/references/providers.md)

</details>

<details>
    <summary><strong>Demographic Analysis</strong></summary>

### Demographic Analysis

Identify population variables and retrieve Census statistical records using confirmed dataset names, reference years, and geographic selectors. United Nations and WorldPop catalog operations support international dataset discovery; they do not themselves return population observations.

[Skill instructions](skittles/demographic_analysis/SKILL.md) · [Provider guidance](skittles/demographic_analysis/references/providers.md)

</details>

<details>
    <summary><strong>How Skittles selects and executes tools</strong></summary>

### Skill execution

1. The host chooses the skill appropriate to the task.
2. The host enables only the required operation names.
3. Fonky creates a task-specific registry from the existing catalog.
4. The registry exports tool descriptions in a supported AI provider's format.
5. The host dispatches the requested operation through the same registry and examines the returned result.

A registry starts with the selected names, not every available operation. Unknown, duplicate, or out-of-profile selections are rejected. A compatible host is needed to discover skill instructions and coordinate model calls.

```python
from fonky.skittles.legislative_research import create_registry

registry = create_registry( [ 'congress_get_bill' ] )
tools = registry.to_openai_responses( )

result = registry.execute( name='congress_get_bill', arguments={
    'congress': 119,
    'bill_type': 'hr',
    'bill_number': 1
} )
```

This example selects one operation for retrieving a specific bill. The same registry supplies its tool description and executes authorized calls. Appropriate Congress.gov credentials and network access are required.

[Skittles guide](skittles/README.md) · [Skittles API reference](docs/api/skittles.md)

</details>

## :jigsaw: Monky — Tool discovery and selection

<details>
    <summary><strong>Catalog, registry, and tool execution</strong></summary>

### Tool discovery and selection

Monky is the shared tool-management layer used by Skittles. It separates the operations available in Fonky from the smaller collection that a particular application or agent is authorized to use.

| Component | Function |
| --- | --- |
| `Entry` | Describes a named operation, its domain, and its implementation binding. |
| `Catalog` | Lists available operations, searches their metadata, and resolves selected tool definitions. |
| `Registry` | Maintains the operation names enabled for a particular task. |
| Schema exports | Describe permitted arguments in supported OpenAI, Gemini, and Grok function-calling formats. |
| Execution | Resolves a selected callable and returns a result envelope containing success status, data, error information, and metadata. |

A registry can be used independently of a skill. It is an application-level selection boundary, not a security sandbox or a complete AI runtime.

[Monky API reference](docs/api/monky.md)

</details>

<a id="local-automation"></a>

## :desktop_computer: Local automation

Local automation allows a Python application to interact with supported files, SQLite databases, Office documents, and desktop applications without requiring a cloud AI API key for the local operation itself.

<details>
    <summary><strong>Standalone local-operation classes</strong></summary>

### Local-operation classes

The nine classes in `fonky.loco` maintain operation-specific state and expose reusable methods for direct Python use.

| Class | What it does | How it works |
| --- | --- | --- |
| `File` | Reads, writes, lists, copies, moves, hashes, and archives files. | Uses Python filesystem and archive libraries, optionally restricting access to a configured directory. |
| `Data` | Reads and modifies SQLite databases, manages transactions, and creates backups. | Uses SQLite connections and parameterized statements; pandas supports DataFrame operations. |
| `Calculator` | Performs arithmetic, percentages, and expression evaluation. | Uses Python arithmetic and restricted expression parsing rather than arbitrary code evaluation. |
| `Shell` | Runs approved executable commands and reports system information. | Uses subprocess execution with an executable allowlist and no shell interpolation. |
| `Excel` | Reads and edits workbooks, cells, ranges, formulas, tables, and charts. | Uses file-backed workbook libraries or live Microsoft Excel COM automation. |
| `Word` | Reads and creates documents, edits text, and inserts tables and images. | Uses document-file libraries or live Microsoft Word COM automation. |
| `PowerPoint` | Creates presentations, inserts slides and content, and edits presentations. | Uses presentation-file libraries or live Microsoft PowerPoint COM automation. |
| `Outlook` | Inspects messages, creates drafts, manages appointments, and performs explicitly approved sending. | Connects to classic Microsoft Outlook for Windows through COM. |
| `Windows` | Finds and interacts with windows and controls and captures screenshots. | Uses Windows UI Automation through pywinauto. |

File-backed Office operations do not require a running Office application. Live COM operations require Windows and installed Office software; Outlook requires classic Outlook, not the new Outlook application. Some capabilities, including live Excel macro execution, are only available through COM.

</details>

<details>
    <summary><strong>Local AI tools — 29 selected operations</strong></summary>

### Local AI tools

The `loco.Tools` class exposes a narrower collection of complete operations suitable for registration by an AI host. Standalone functions in `fonky.loco` delegate to a fresh Tools instance for each call.

| Group | Count | Available AI operations |
| --- | ---: | --- |
| Calculator | 2 | Arithmetic expressions and percentages |
| Files | 5 | List, read, check existence, inspect metadata, calculate a hash |
| SQLite | 3 | List tables, inspect schemas, execute bounded read-only queries |
| Excel | 4 | List worksheets, read cells and ranges, write permitted ranges |
| Word | 4 | Read, create, append, replace text |
| PowerPoint | 3 | Create presentations, add slides, add text |
| Outlook | 4 | List, search, read messages, create drafts |
| Windows | 2 | List visible windows and inspect controls |
| System | 2 | System information and disk usage |

These operations do not expose unrestricted shell execution, sending mail, destructive file or database operations, live Office COM sessions, or VBA macro execution to the model. Those capabilities, where implemented, remain separate direct Python operations.

[Local AI tool index](docs/api/loco-tools.md)

</details>

<details>
    <summary><strong>Host permissions and operating boundaries</strong></summary>

### Host permissions

The host application, not the model, controls the configuration that authorizes local actions.

| Environment variable | Purpose |
| --- | --- |
| `FONKY_LOCAL_ROOT` | Approved directory for model-facing filesystem and database operations. |
| `FONKY_LOCAL_WRITE_ENABLED` | Set to `1` to permit selected Office writes; also required for Outlook draft creation. |
| `FONKY_LOCAL_OUTLOOK_ENABLED` | Set to `1` to permit selected Outlook operations. |
| `FONKY_LOCAL_DESKTOP_ENABLED` | Set to `1` to permit inspection of Windows desktop windows and controls. |

Local file paths supplied to AI tools must be relative to the configured workspace. SQLite agent queries use read-only connections and bounded results. Excel agent ranges are limited to 500 rows and 50 columns. Outlook draft creation requires both Outlook and write permissions.

These controls supplement, rather than replace, operating-system permissions, user consent, isolation, and application-level security.

</details>

<details>
    <summary><strong>Example — calculate a value and create a workbook</strong></summary>

### Direct Python example

```python
from fonky.loco import Calculator, Excel

calculator = Calculator( )
print( calculator.evaluate_expression( '(12 + 8) / 4' ) )

excel = Excel( backend='file' )
excel.create_workbook( )
excel.write_cell( 'Sheet', 'A1', 'Budget' )
excel.save_workbook( 'budget.xlsx' )
excel.close_workbook( )
```

The calculator evaluates the expression locally. Excel creates a workbook, writes a value to its first worksheet, saves the file, and closes the workbook.

[Local automation guide](docs/user-guide/Local-Automation.md)

</details>

<a id="provider-integrations"></a>

## :robot: Provider integrations

![Fonky AI tool integrations](resources/images/ai-tools.png)

Fonky supports six AI-provider and agent-framework integrations. Each adapter uses its own platform's expected tool format while delegating the actual operation to the common Fonky implementation.

<details>
    <summary><strong>OpenAI, Claude, Gemini, Grok, Mistral, and LangChain</strong></summary>

### Integration contracts

| Platform | Package | How it works |
| --- | --- | --- |
| OpenAI Agents SDK | `fonky.gpt.tools` | Exposes decorated function tools for an OpenAI agent runtime. |
| Anthropic Claude | `fonky.claude.tools` | Exposes beta-tool objects; results are returned as strings or supported Anthropic content blocks. |
| Google ADK | `fonky.gemini.tools` | Exposes typed Python callables for registration with Google ADK. |
| xAI Grok | `fonky.grok.tools` | Supplies executable callables and explicit tool declarations for a host-managed tool-call loop. |
| Mistral AI | `fonky.mistral.tools` | Supplies executable callables and JSON function declarations; results are associated with the matching tool-call identifier. |
| LangChain | `fonky.langchain.tools` | Exposes decorated LangChain tools with argument schemas. |

Provider integrations do not depend on one another for their implementations. Applications using manual tool-call loops must serialize structured results into the format required by the provider.

</details>

<details>
    <summary><strong>Example — equip an OpenAI research assistant</strong></summary>

### Research assistant

```python
from agents import Agent, Runner
from fonky.gpt.tools import fetch_arxiv, fetch_wikipedia

agent = Agent( name='Research Assistant',
    instructions='Use the supplied Fonky tools when needed.',
    tools=[ fetch_arxiv, fetch_wikipedia ] )

result = Runner.run_sync( agent,
    'Research retrieval augmented generation.' )

print( result.final_output )
```

The application registers two research tools. When the model requests one of them, the agent runtime invokes the Fonky implementation and returns the information to the model. This example requires the configured OpenAI credentials and access to the selected information sources.

[Provider integration guide](docs/user-guide/providers.md)

</details>

<a id="getting-started"></a>

## :gear: Getting started

<details>
    <summary><strong>Installation</strong></summary>

### Installation

Python 3.11 or later is required by the project configuration. Install Fonky in a dedicated environment so its dependencies remain separate from other applications.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip wheel
python -m pip install fonky
python -m pip check
```

To install the source from a local repository checkout:

```powershell
python -m pip install -e .
```

For supported browser-based operations, install Chromium when needed:

```powershell
python -m playwright install chromium
```

For the optional local Office and desktop dependencies, install from a checkout:

```powershell
python -m pip install -e '.[local]'
```

Availability of the latest features in a published distribution depends on the published release.

</details>

<details>
    <summary><strong>API credentials and configuration</strong></summary>

### Configuration

![Fonky API configuration](resources/images/fonky-apikeys.png)

An API key is a credential used by an application to identify itself to an external service. Fonky reads configured settings through `config.py`; only configure the services needed by the intended workflow.

| Service family | Example settings |
| --- | --- |
| AI providers | `OPENAI_API_KEY`, `CLAUDE_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`, `MISTRAL_API_KEY` |
| Government and research | `CONGRESS_API_KEY`, `GOVINFO_API_KEY`, `CENSUS_API_KEY`, `NASA_API_KEY` |
| Mapping and environment | `GOOGLE_API_KEY`, `GEOCODING_API_KEY`, `AIRNOW_API_KEY`, `WEATHERAPI_API_KEY` |
| Authorized storage and mail | Service-account, OAuth, and other provider-specific settings |
| Local tools | `FONKY_LOCAL_ROOT` and the relevant host permission flags |

Set credentials in the operating-system environment before importing the relevant Fonky modules. Do not commit credentials to a repository or include them in model prompts.

```powershell
$env:FONKY_LOCAL_ROOT = "C:\Work\Fonky"
```

[API setup](resources/API-Setup.md) · [Complete configuration reference](resources/Configuration.md)

</details>

<details>
    <summary><strong>Testing and platform requirements</strong></summary>

### Testing

The repository contains automated tests for tool integrations, data retrieval, local operations, and Skittles. Tests that require optional libraries, provider credentials, or a particular operating system have corresponding environment requirements.

```powershell
$env:PYTHONPATH = (Split-Path -Parent (Get-Location).Path)
python -m pip install -e '.[test]'
python -m pytest tests/test_skittles.py
python -m unittest discover -s tests -p test_loco.py -v
python -m unittest discover -s tests -p test_loco_tools.py -v
```

Live desktop and Office automation must be verified on a suitably configured Windows workstation. External data retrieval depends on service availability, credentials, and network access.

[Development guide](docs/development.md) · [Repository workflows](.github/workflows)

</details>

<a id="documentation"></a>

## :books: Documentation

| Resource | Description |
| --- | --- |
| [Documentation website](https://is-leeroy-jenkins.github.io/fonky/) | Published user guides and generated API documentation |
| [User guide](resources/User-Guide.md) | Examples of research, loading, extraction, and processing workflows |
| [Tool index](resources/Tools.md) | Available operations and provider interfaces |
| [Architecture](docs/architecture.md) | Shared implementation and provider contracts |
| [Configuration](resources/Configuration.md) | Environment settings and credentials |
| [Local automation](docs/user-guide/Local-Automation.md) | Office, desktop, file, database, and host controls |
| [Skittles](skittles/README.md) | Agent skill discovery, selection, and execution |
| [API reference](docs/api/index.md) | Module and callable documentation |

## :scroll: License

Fonky is distributed under the [MIT License](LICENSE.txt).

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE.txt)

Copyright © 2026 Terry D. Eppler.
