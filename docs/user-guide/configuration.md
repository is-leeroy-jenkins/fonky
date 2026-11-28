# Configuration & API Keys

Fonky centralizes environment-backed credentials and service settings in `config.py`. The module
reads these values during import with `os.getenv(...)`.

## Credential and Service Variables

| `config.py` constant | Environment variable | Service / setting |
|---|---|---|
| `AGENTS` | `FONKY_USER_AGENT` | HTTP user agent (default `Fonky/0.1.0`) |
| `WEB_ALLOW_PRIVATE_NETWORK` | `FONKY_WEB_ALLOW_PRIVATE_NETWORK` | Permit nonpublic destinations (default false; trusted deployments only) |
| `WEB_ALLOW_BROWSER` | `FONKY_WEB_ALLOW_BROWSER` | Permit Playwright execution (default false; requires isolated network egress) |
| `WEB_MAX_RESPONSE_BYTES` | `FONKY_WEB_MAX_RESPONSE_BYTES` | Positive decoded HTTP body limit (default 8388608 bytes) |
| `WEB_MAX_REDIRECTS` | `FONKY_WEB_MAX_REDIRECTS` | Nonnegative HTTP redirect limit (default 5) |
| `AIRNOW_API_KEY` | `AIRNOW_API_KEY` | AirNow |
| `CLAUDE_API_KEY` | `CLAUDE_API_KEY` | Anthropic Claude |
| `CONGRESS_API_KEY` | `CONGRESS_API_KEY` | Congress.gov / congressional data |
| `CHROMA_API_KEY` | `CHROMA_API_KEY` | Chroma |
| `CHROMA_TENET_ID` | `CHROMA_TENET_ID` | Chroma tenant identifier |
| `GEOAPIFY_API_KEY` | `GEOAPIFY_API_KEY` | Geoapify |
| `GEOCODING_API_KEY` | `GEOCODING_API_KEY` | Geocoding service |
| `GEMINI_API_KEY` | `GEMINI_API_KEY` | Google Gemini |
| `GOOGLE_API_KEY` | `GOOGLE_API_KEY` | Google APIs / Programmable Search |
| `GOOGLE_CSE_ID` | `GOOGLE_CSE_ID` | Google Programmable Search Engine ID |
| `GOOGLE_CLOUD_PROJECT_ID` | `GOOGLE_CLOUD_PROJECT_ID` | Google Cloud project |
| `GOOGLE_CLOUD_LOCATION` | `GOOGLE_CLOUD_LOCATION` | Google Cloud location |
| `GOVINFO_API_KEY` | `GOVINFO_API_KEY` | GovInfo |
| `GOOGLE_GENAI_USE_VERTEXAI` | `GOOGLE_GENAI_USE_VERTEXAI` | Google GenAI Vertex AI mode |
| `GOOGLE_WEATHER_API_KEY` | `GOOGLE_WEATHER_API_KEY` | Google Weather |
| `GOOGLE_ACCOUNT_FILE` | `GOOGLE_ACCOUNT_CREDENTIALS` | Google service-account credentials file |
| `GOOGLE_DRIVE_TOKEN_PATH` | `GOOGLE_DRIVE_TOKEN_PATH` | Google Drive OAuth token path |
| `GOOGLE_DRIVE_FOLDER_ID` | `GOOGLE_DRIVE_FOLDER_ID` | Default Google Drive folder |
| `HUGGINGFACE_API_KEY` | `HUGGINGFACE_API_KEY` | Hugging Face |
| `IPINFO_API_KEY` | `IPINFO_API_KEY` | IPinfo |
| `OPENAI_API_KEY` | `OPENAI_API_KEY` | OpenAI |
| `PINECONE_API_KEY` | `PINECONE_API_KEY` | Pinecone |
| `LANGSMITH_API_KEY` | `LANGSMITH_API_KEY` | LangSmith |
| `LLAMAINDEX_API_KEY` | `LLAMAINDEX_API_KEY` | LlamaIndex |
| `LLAMACLOUD_API_KEY` | `LLAMACLOUD_API_KEY` | LlamaCloud |
| `MISTRAL_API_KEY` | `MISTRAL_API_KEY` | Mistral |
| `NASA_API_KEY` | `NASA_API_KEY` | NASA APIs |
| `NASA_EARTHDATA_TOKEN` | `NASA_EARTHDATA_TOKEN` | NASA Earthdata |
| `NEWS_API_KEY` | `NEWSAPI_API_KEY` | NewsAPI |
| `THENEWS_API_KEY` | `THENEWSAPI_API_KEY` | TheNewsAPI |
| `WEATHERAPI_API_KEY` | `WEATHERAPI_API_KEY` | WeatherAPI |
| `XAI_API_KEY` | `XAI_API_KEY` | xAI |
| `O365_CLIENT_ID` | `O365_CLIENT_ID` | Microsoft 365 OAuth client ID |
| `O365_CLIENT_SECRET` | `O365_CLIENT_SECRET` | Microsoft 365 OAuth client secret |
| `OPENAQ_API_KEY` | `OPENAQ_API_KEY` | OpenAQ |
| `OPENSKY_API_CLIENT_ID` | `OPENSKY_API_CLIENT_ID` | OpenSky API client ID |
| `OPENSKY_API_CREDENTIALS` | `OPENSKY_API_CREDENTIALS` | OpenSky API credentials |
| `OPENSKY_API_CLIENT_SECRET` | `OPENSKY_API_CLIENT_SECRET` | OpenSky OAuth client secret; falls back to `OPENSKY_API_CREDENTIALS` |
| `CENSUS_API_KEY` | `CENSUS_API_KEY` | U.S. Census |
| `SOCRATA_API_KEY` | `SOCRATA_API_KEY` | Socrata |
| `HEALTHDATA_API_KEY` | `HEALTHDATA_API_KEY` | HealthData.gov |
| `USGS_WATERDATA_API_KEY` | `USGS_API_KEY` | USGS |
| `DATA_GOV_API_KEY` | `DATAGOV_API_KEY` | Data.gov |
| `FIRMS_MAP_KEY` | `FIRMS_MAP_KEY` | NASA FIRMS |
| `PURPLEAIR_API_KEY` | `PURPLEAIR_API_KEY` | PurpleAir |
| `SKY_MAP_TOKEN` | `SKY_MAP_TOKEN` | Sky Map |

## Minimal Provider Configuration

### OpenAI Agents SDK

```dotenv
OPENAI_API_KEY=
```

### Google Gemini / ADK

```dotenv
GEMINI_API_KEY=
```

Google services used by individual Fonky tools may additionally require:

```dotenv
GOOGLE_API_KEY=
GOOGLE_CSE_ID=
GOOGLE_WEATHER_API_KEY=
GOOGLE_CLOUD_PROJECT_ID=
GOOGLE_CLOUD_LOCATION=
GOOGLE_GENAI_USE_VERTEXAI=
GOOGLE_ACCOUNT_CREDENTIALS=
GOOGLE_DRIVE_TOKEN_PATH=
GOOGLE_DRIVE_FOLDER_ID=
```

### Mistral AI

```dotenv
MISTRAL_API_KEY=
```

### xAI Grok

```dotenv
XAI_API_KEY=
```

### LangChain / LangSmith

LangChain tools themselves do not require a single universal API key. Configure the credentials
for the underlying provider or service used by each tool. LangSmith tracing uses:

```dotenv
LANGSMITH_API_KEY=
```

## Public Data and Government Services

```dotenv
CONGRESS_API_KEY=
GOVINFO_API_KEY=
DATAGOV_API_KEY=
CENSUS_API_KEY=
SOCRATA_API_KEY=
HEALTHDATA_API_KEY=
USGS_API_KEY=
```

## Environmental and Weather Services

```dotenv
AIRNOW_API_KEY=
OPENAQ_API_KEY=
PURPLEAIR_API_KEY=
FIRMS_MAP_KEY=
GOOGLE_WEATHER_API_KEY=
WEATHERAPI_API_KEY=
```

## Geospatial Services

```dotenv
GEOAPIFY_API_KEY=
GEOCODING_API_KEY=
IPINFO_API_KEY=
```

## NASA and Astronomy Services

```dotenv
NASA_API_KEY=
NASA_EARTHDATA_TOKEN=
SKY_MAP_TOKEN=
OPENSKY_API_CLIENT_ID=
OPENSKY_API_CLIENT_SECRET=
OPENSKY_API_CREDENTIALS=
```

## News Services

```dotenv
NEWSAPI_API_KEY=
THENEWSAPI_API_KEY=
```

## Vector, Model, and AI Services

```dotenv
CLAUDE_API_KEY=
HUGGINGFACE_API_KEY=
MISTRAL_API_KEY=
PINECONE_API_KEY=
CHROMA_API_KEY=
CHROMA_TENET_ID=
LLAMAINDEX_API_KEY=
LLAMACLOUD_API_KEY=
```

## Microsoft 365

```dotenv
O365_CLIENT_ID=
O365_CLIENT_SECRET=
```

## Complete `.env` Template

```dotenv
AIRNOW_API_KEY=
CLAUDE_API_KEY=
CONGRESS_API_KEY=
CHROMA_API_KEY=
CHROMA_TENET_ID=
GEOAPIFY_API_KEY=
GEOCODING_API_KEY=
GEMINI_API_KEY=
GOOGLE_API_KEY=
GOOGLE_CSE_ID=
GOOGLE_CLOUD_PROJECT_ID=
GOOGLE_CLOUD_LOCATION=
GOVINFO_API_KEY=
GOOGLE_GENAI_USE_VERTEXAI=
GOOGLE_WEATHER_API_KEY=
GOOGLE_ACCOUNT_CREDENTIALS=
GOOGLE_DRIVE_TOKEN_PATH=
GOOGLE_DRIVE_FOLDER_ID=
HUGGINGFACE_API_KEY=
IPINFO_API_KEY=
OPENAI_API_KEY=
PINECONE_API_KEY=
LANGSMITH_API_KEY=
LLAMAINDEX_API_KEY=
LLAMACLOUD_API_KEY=
MISTRAL_API_KEY=
NASA_API_KEY=
NASA_EARTHDATA_TOKEN=
NEWSAPI_API_KEY=
THENEWSAPI_API_KEY=
WEATHERAPI_API_KEY=
XAI_API_KEY=
O365_CLIENT_ID=
O365_CLIENT_SECRET=
OPENAQ_API_KEY=
OPENSKY_API_CLIENT_ID=
OPENSKY_API_CLIENT_SECRET=
OPENSKY_API_CREDENTIALS=
CENSUS_API_KEY=
SOCRATA_API_KEY=
HEALTHDATA_API_KEY=
USGS_API_KEY=
DATAGOV_API_KEY=
FIRMS_MAP_KEY=
PURPLEAIR_API_KEY=
SKY_MAP_TOKEN=
```

## Source Binding Notes

The Python constant name and the environment-variable name are not always identical:

| Python constant | Environment variable |
|---|---|
| `GOOGLE_ACCOUNT_FILE` | `GOOGLE_ACCOUNT_CREDENTIALS` |
| `NEWS_API_KEY` | `NEWSAPI_API_KEY` |
| `THENEWS_API_KEY` | `THENEWSAPI_API_KEY` |
| `USGS_WATERDATA_API_KEY` | `USGS_API_KEY` |
| `DATA_GOV_API_KEY` | `DATAGOV_API_KEY` |
| `OPENSKY_API_CLIENT_SECRET` | `OPENSKY_API_CLIENT_SECRET` |

!!! note "OpenSky client-secret compatibility"
    Configure `OPENSKY_API_CLIENT_ID` and `OPENSKY_API_CLIENT_SECRET` for OAuth authentication.
    Existing deployments using `OPENSKY_API_CREDENTIALS` as the secret remain supported when the dedicated secret is unset.

## Secret Handling

Keep populated `.env` files, OAuth tokens, service-account files, and other credentials outside
source control. Commit only empty templates or documented variable names.

## Web retrieval security

WebFetcher checks initial and redirect destinations for public DNS addresses by default and rejects oversized decoded HTTP bodies before HTML parsing. It disables implicit environment proxies and netrc credentials for its HTTP requests. DNS checks are not connection pinning and cannot prevent DNS rebinding; enforce network egress restrictions independently. Browser retrieval is disabled by default because redirects and subresources cannot be fully controlled by URL prechecks. Enable it only in a separately isolated browser environment. The crawler's `max_bytes` remains a separate extraction limit; it does not increase the deployment body limit.

GovInfo (`GovData`), Congress.gov, AirNow and NASA FIRMS retain authentication credentials in internal request state but exclude the authentication query parameter or FIRMS map-key path segment from returned request metadata. Raw provider payloads remain unchanged; callers must not expose internal request state directly to agents.

### Constructor-owned credentials

TheNews, GoogleSearch, GoogleGeocoding, SpaceWeather and OpenSky use configuration loaded by their constructors. Their retrieval methods and corresponding agent tools no longer accept `api_key`, `cse_id`, `client_id` or `client_secret` overrides. Configure `THENEWSAPI_API_KEY`, `GOOGLE_API_KEY`, `GOOGLE_CSE_ID`, `NASA_API_KEY`, and the OpenSky OAuth variables before creating clients. NASA DONKI retains its documented DEMO_KEY fallback; OpenSky retains anonymous access when both credentials are absent.
