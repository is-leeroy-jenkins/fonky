'''
  ******************************************************************************************
      Assembly:                Fonky
      Filename:                monky.py
      Author:                  Terry D. Eppler
      Created:                 11-29-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        11-29-2026
  ******************************************************************************************
  <copyright file='monky.py' company='Terry D. Eppler'>

	     Fonky is a Python framework for retrieving, loading, and extracting information for data and model workflows.
	     Copyright ©  2025  Terry Eppler

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”),
     to deal in the Software without restriction,
     including without limitation the rights to use,
     copy, modify, merge, publish, distribute, sublicense,
     and/or sell copies of the Software,
     and to permit persons to whom the Software is furnished to do so,
     subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
     FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT.
     IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
     DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
     ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
     DEALINGS IN THE SOFTWARE.

     You can contact me at:  terryeppler@gmail.com or eppler.terry@epa.gov

  </copyright>
  <summary>
    Provides explicit tool discovery, selection, schema export, and execution for Fonky.
  </summary>
  ******************************************************************************************
'''
from __future__ import annotations
import datetime as dt
import inspect
import json
import re
from importlib import import_module
from typing import Any, Callable, Dict, List, get_type_hints
from pydantic import BaseModel, ConfigDict, TypeAdapter
from .boogr import Error, Logger, redact_credentials
from .models import Result, ToolDef, serialize_value


def throw_if( name: str, value: object ) -> None:
	"""Validate that a required argument has a usable value.

	Purpose:
	    Rejects missing values, blank text, and empty required collections.

	Args:
	    name (str): Argument name.
	    value (object): Runtime value to validate.

	Returns:
	    None: Validation succeeds silently.

	Raises:
	    ValueError: If the value is missing, blank, or an empty collection.
	"""
	if value is None:
		raise ValueError( f'Argument "{name}" cannot be empty!' )

	if isinstance( value, str ) and not value.strip( ):
		raise ValueError( f'Argument "{name}" cannot be empty!' )

	if isinstance( value, (list, tuple, dict, set) ) and len( value ) == 0:
		raise ValueError( f'Argument "{name}" cannot be empty!' )


class Entry( BaseModel ):
	"""Describe an explicitly registered Fonky operation.

	Purpose:
	    Stores discovery metadata without importing or constructing a provider.

	Attributes:
	    name (str): Unique public tool name.
	    category (str): Functional domain.
	    description (str): Agent-facing description.
	    provider (str): Class name in fetchers.py, or empty for custom tools.
	    method (str): Provider method name, or empty for custom tools.
	    factory (Callable | None): Trusted factory returning a fresh ToolDef for custom tools.
	"""
	model_config = ConfigDict( frozen=True, arbitrary_types_allowed=True )
	name: str
	category: str
	description: str
	provider: str = ''
	method: str = ''
	factory: Callable[ [], ToolDef ] | None = None

class Catalog( ):
	"""Maintain the discoverable collection of approved tool definitions.

	Purpose:
	    Separates available capabilities from an agent's enabled tools and defers provider
	    imports until a specific operation is requested.

	Attributes:
	    entries (Dict[str, Entry]): Catalog entries indexed by public tool name.
	"""
	entries: Dict[ str, Entry ]

	def __init__( self, include_defaults: bool=True ) -> None:
		"""Initialize the catalog.

		Purpose:
		    Creates an independent catalog with optional built-in fetcher metadata.

		Args:
		    include_defaults (bool): Include built-in entries; defaults to True.
		"""
		self.entries = { }
		if include_defaults:
			self.entries = { entry.name: entry for entry in DEFAULT_ENTRIES }

	def register( self, entry: Entry ) -> None:
		"""Register a custom tool.

		Purpose:
		    Adds a trusted factory-backed entry without replacing an existing name.

		Args:
		    entry (Entry): Custom tool metadata and factory.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( entry, Entry ):
				raise TypeError( 'Argument "entry" must be Entry.' )
			throw_if( 'entry', entry )
			if not isinstance( entry.name, str ):
				raise TypeError( 'Argument "name" must be str.' )
			throw_if( 'name', entry.name )
			if not isinstance( entry.category, str ):
				raise TypeError( 'Argument "category" must be str.' )
			throw_if( 'category', entry.category )
			if not isinstance( entry.description, str ):
				raise TypeError( 'Argument "description" must be str.' )
			throw_if( 'description', entry.description )
			if not re.fullmatch( r'[A-Za-z0-9_-]{1,64}', entry.name ) or entry.name in self.entries:
				raise ValueError( 'Invalid or duplicate tool name.' )
			if entry.factory is None or not callable(
					entry.factory ) or entry.provider or entry.method:
				raise ValueError(
					'Custom tools require a trusted factory and no provider binding.' )
			self.entries[ entry.name ] = entry
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'register( self, entry: Entry ) -> None'
			Logger( ).write( exception )
			raise exception from None

	def get_entry( self, name: str ) -> Entry:
		"""Retrieve tool metadata.

		Purpose:
		    Resolves an exact catalog name without importing its provider.

		Args:
		    name (str): Registered public tool name.

		Returns:
		    Entry: Immutable tool metadata.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( name, str ):
				raise TypeError( 'Argument "name" must be str.' )
			throw_if( 'name', name )
			return self.entries[ name ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'get_entry( self, name: str ) -> Entry'
			Logger( ).write( exception )
			raise exception from None

	def list_tools( self ) -> List[ Dict[ str, str ] ]:
		"""List available tools.

		Purpose:
		    Returns discovery metadata without executable factories.

		Returns:
		    List[Dict[str, str]]: Public catalog metadata.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ entry.model_dump( exclude={ 'factory' } ) for entry in self.entries.values( ) ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'list_tools( self ) -> List[ Dict[ str, str ] ]'
			Logger( ).write( exception )
			raise exception from None

	def list_categories( self ) -> List[ str ]:
		"""List tool categories.

		Purpose:
		    Returns distinct functional domains in alphabetical order.

		Returns:
		    List[str]: Available categories.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return sorted( { entry.category for entry in self.entries.values( ) } )
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'list_categories( self ) -> List[ str ]'
			Logger( ).write( exception )
			raise exception from None

	def get_category( self, category: str ) -> List[ Dict[ str, str ] ]:
		"""Find tools in a category.

		Purpose:
		    Filters catalog metadata by exact category.

		Args:
		    category (str): Functional domain.

		Returns:
		    List[Dict[str, str]]: Matching metadata.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( category, str ):
				raise TypeError( 'Argument "category" must be str.' )
			throw_if( 'category', category )
			return [ entry for entry in self.list_tools( ) if entry[ 'category' ] == category ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'get_category( self, category: str ) -> List[ Dict[ str, str ] ]'
			Logger( ).write( exception )
			raise exception from None

	def search_tools( self, query: str ) -> List[ Dict[ str, str ] ]:
		"""Search tool metadata.

		Purpose:
		    Performs case-insensitive substring discovery across names, descriptions, and categories.

		Args:
		    query (str): Nonblank search expression.

		Returns:
		    List[Dict[str, str]]: Matching metadata.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( query, str ):
				raise TypeError( 'Argument "query" must be str.' )
			throw_if( 'query', query )
			return [ entry for entry in self.list_tools( ) if any( query.casefold( ) in
				value.casefold( ) for value in entry.values( ) ) ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'search_tools( self, query: str ) -> List[ Dict[ str, str ] ]'
			Logger( ).write( exception )
			raise exception from None

	def get_tool( self, name: str ) -> ToolDef:
		"""Construct a tool definition.

		Purpose:
		    Creates a fresh provider instance or invokes a trusted custom factory.

		Args:
		    name (str): Registered public tool name.

		Returns:
		    ToolDef: Bound callable and schema.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			entry = self.get_entry( name )
			if entry.factory is not None:
				tool = entry.factory( )
				if not isinstance( tool, ToolDef ):
					raise TypeError( 'Argument "tool" must be ToolDef.' )
				throw_if( 'tool', tool )
				if tool.name != entry.name or tool.category != entry.category:
					raise ValueError( 'Factory tool metadata does not match the catalog.' )
			else:
				module = import_module( '.fetchers', package=__package__ )
				provider = vars( module )[ entry.provider ]( )
				tool = ToolDef.from_method( target=provider, method=entry.method, name=entry.name,
					description=entry.description, category=entry.category, strict=False )
			if tool.strict:
				raise ValueError( 'Strict schemas are not supported by the current schema builder.' )
			handler = tool.resolve_callable( )
			for parameter, annotation in get_type_hints( handler ).items( ):
				if parameter != 'return' and annotation is dt.date:
					tool.parameters[ 'properties' ][ parameter ] = { 'type': 'string',
						'format': 'date' }
			return tool
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Catalog'
			exception.method = 'get_tool( self, name: str ) -> ToolDef'
			Logger( ).write( exception )
			raise exception from None


class Registry( ):
	"""Manage the tool selection for a single agent or task.

	Purpose:
	    Starts with no enabled tools and permits execution only by explicitly selected names.
	    Provider instances are constructed per resolution rather than shared across calls.

	Attributes:
	    catalog (Catalog): Available tool metadata and trusted factories.
	    names (List[str]): Ordered names enabled for the current task.
	"""
	catalog: Catalog
	names: List[ str ]

	def __init__( self, catalog: Catalog | None=None ) -> None:
		"""Initialize an empty registry.

		Purpose:
		    Assigns a catalog without enabling any of its operations.

		Args:
		    catalog (Catalog | None): Optional catalog; creates a default catalog if omitted.
		"""
		self.catalog = catalog if catalog is not None else Catalog( )
		self.names = [ ]

	def register( self, name: str ) -> None:
		"""Enable a catalog tool.

		Purpose:
		    Adds an existing catalog name to the task allowlist. Duplicate registration is rejected.

		Args:
		    name (str): Catalog tool name.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			self.catalog.get_entry( name )
			if name in self.names:
				raise ValueError( 'Tool is already enabled.' )
			self.names.append( name )
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'register( self, name: str ) -> None'
			Logger( ).write( exception )
			raise exception from None

	def unregister( self, name: str ) -> None:
		"""Disable a tool.

		Purpose:
		    Removes an enabled name without modifying the catalog.

		Args:
		    name (str): Enabled tool name.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( name, str ):
				raise TypeError( 'Argument "name" must be str.' )
			throw_if( 'name', name )
			self.names.remove( name )
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'unregister( self, name: str ) -> None'
			Logger( ).write( exception )
			raise exception from None

	def select( self, names: List[ str ] ) -> None:
		"""Replace the active tool selection.

		Purpose:
		    Validates all names before replacing the allowlist. An empty list disables all tools.

		Args:
		    names (List[str]): Ordered unique catalog names.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( names, list ):
				raise TypeError( 'Argument "names" must be list.' )
			for name in names:
				self.catalog.get_entry( name )
			if len( set( names ) ) != len( names ):
				raise ValueError( 'Duplicate tool names are not permitted.' )
			self.names = names.copy( )
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'select( self, names: List[ str ] ) -> None'
			Logger( ).write( exception )
			raise exception from None

	def list_tools( self ) -> List[ Dict[ str, str ] ]:
		"""List enabled tools.

		Purpose:
		    Returns metadata for the active selection in selection order.

		Returns:
		    List[Dict[str, str]]: Enabled tool metadata.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ self.catalog.get_entry( name ).model_dump( exclude={ 'factory' } )
				for name in self.names ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'list_tools( self ) -> List[ Dict[ str, str ] ]'
			Logger( ).write( exception )
			raise exception from None

	def get_tool( self, name: str ) -> ToolDef:
		"""Resolve an enabled tool.

		Purpose:
		    Rejects names outside the active selection before constructing a provider.

		Args:
		    name (str): Enabled tool name.

		Returns:
		    ToolDef: Fresh bound tool definition.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if not isinstance( name, str ):
				raise TypeError( 'Argument "name" must be str.' )
			throw_if( 'name', name )
			if name not in self.names:
				raise PermissionError( 'Tool is not enabled for this registry.' )
			return self.catalog.get_tool( name )
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'get_tool( self, name: str ) -> ToolDef'
			Logger( ).write( exception )
			raise exception from None

	def get_tools( self ) -> List[ ToolDef ]:
		"""Resolve enabled tools.

		Purpose:
		    Constructs definitions for the current selection.

		Returns:
		    List[ToolDef]: Enabled bound definitions.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ self.get_tool( name ) for name in self.names ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'get_tools( self ) -> List[ ToolDef ]'
			Logger( ).write( exception )
			raise exception from None

	def to_openai( self ) -> List[ Dict[ str, Any ] ]:
		"""Export OpenAI Chat Completions.

		Purpose:
		    Exports only enabled tool schemas using existing ToolDef conversions.

		Returns:
		    List[Dict[str, Any]]: Provider-facing declarations.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ tool.to_openai( ) for tool in self.get_tools( ) ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'to_openai( self ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception from None

	def to_openai_responses( self ) -> List[ Dict[ str, Any ] ]:
		"""Export OpenAI Responses.

		Purpose:
		    Exports only enabled tool schemas using existing ToolDef conversions.

		Returns:
		    List[Dict[str, Any]]: Provider-facing declarations.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ { 'type': 'function', **tool.to_openai( )[ 'function' ] }
				for tool in self.get_tools( ) ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'to_openai_responses( self ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception from None

	def to_grok( self ) -> List[ Dict[ str, Any ] ]:
		"""Export Grok Chat Completions.

		Purpose:
		    Exports only enabled tool schemas using existing ToolDef conversions.

		Returns:
		    List[Dict[str, Any]]: Provider-facing declarations.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ tool.to_grok( ) for tool in self.get_tools( ) ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'to_grok( self ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception from None

	def to_gemini( self ) -> List[ Dict[ str, Any ] ]:
		"""Export Gemini function declarations.

		Purpose:
		    Exports only enabled tool schemas using existing ToolDef conversions.

		Returns:
		    List[Dict[str, Any]]: Provider-facing declarations.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			return [ tool.to_gemini( ) for tool in self.get_tools( ) ]
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'to_gemini( self ) -> List[ Dict[ str, Any ] ]'
			Logger( ).write( exception )
			raise exception from None

	def execute( self, name: str, arguments: Dict[ str, Any ] ) -> Dict[ str, Any ]:
		"""Execute an enabled tool.

		Purpose:
		    Binds explicit arguments, converts ISO dates at the JSON boundary, validates supplied
		    types, and returns the Fonky result envelope.

		Args:
		    name (str): Enabled tool name.
		    arguments (Dict[str, Any]): Named arguments; an empty dictionary is valid.

		Returns:
		    Dict[str, Any]: Success or failure envelope without diagnostic traces.

		"""
		try:
			if not isinstance( arguments, dict ):
				raise TypeError( 'Argument "arguments" must be dict.' )
			tool = self.get_tool( name )
			handler = tool.resolve_callable( )
			bound = inspect.signature( handler ).bind( **arguments )
			annotations = get_type_hints( handler )
			for key, value in bound.arguments.items( ):
				if key in annotations:
					annotation = annotations[ key ]
					if annotation is dt.date and isinstance( value, str ):
						value = dt.date.fromisoformat( value )
					bound.arguments[ key ] = TypeAdapter( annotation ).validate_python( value, strict=True )
			result = handler( *bound.args, **bound.kwargs )
			data = self.serialize_result( result )
			return { 'ok': True, 'name': tool.name, 'data': data, 'error': None,
				'metadata': { 'category': tool.category, 'source_module': tool.source_module,
					'source_class': tool.source_class, 'method': tool.method,
					'callable_name': tool.callable_name } }
		except Exception as e:
			exception = e if isinstance( e, Error ) else Error( e )
			if not isinstance( e, Error ):
				exception.module = 'monky'
				exception.cause = 'Registry'
				exception.method = 'execute( self, name: str, arguments: Dict[ str, Any ] ) -> Dict[ str, Any ]'
			if not exception.logged:
				Logger( ).write( exception )
			return { 'ok': False, 'name': redact_credentials( name ) if isinstance( name, str ) else None,
				'data': None, 'error': { 'type': exception.type.__name__,
					'message': 'Tool execution failed. See the local exception log.' }, 'metadata': { } }

	def serialize_result( self, value: Any ) -> Any:
		"""Serialize a tool result.

		Purpose:
		    Uses redacted HTTP results and existing Fonky serialization for other supported values; rejects nonfinite JSON values.

		Args:
		    value (Any): Returned provider value.

		Returns:
		    Any: JSON-compatible result.

		Raises:
		    Error: If validation or the operation fails.
		"""
		try:
			if isinstance( value, Result ):
				return value.to_tool_dict( )
			if isinstance( value, dict ):
				return { str( key ): self.serialize_result( item ) for key, item in value.items( )
					if
					str( key ).casefold( ) not in ('api_key', 'apikey', 'authorization', 'cookie',
						'set-cookie', 'x-api-key', 'x-app-token', 'access_token', 'refresh_token',
						'client_secret') }
			if isinstance( value, (list, tuple) ):
				return [ self.serialize_result( item ) for item in value ]
			if isinstance( value, str ):
				return redact_credentials( value )
			if value is None or isinstance( value, (bool, int, float) ):
				json.dumps( value, allow_nan=False )
				return value
			return self.serialize_result( serialize_value( value ) )
		except Error:
			raise
		except Exception as e:
			exception = Error( e )
			exception.module = 'monky'
			exception.cause = 'Registry'
			exception.method = 'serialize_result( self, value: Any ) -> Any'
			Logger( ).write( exception )
			raise exception from None


# ---------------- BUILT-IN TOOL CATALOG ----------------

DEFAULT_ENTRIES: tuple[ Entry, ... ] = (
	Entry( name='congress_list_sessions', category='government',
		description='List congressional sessions.', provider='Congress',
		method='fetch_congresses' ),
	Entry( name='congress_list_bills', category='government',
		description='List bills in a Congress.', provider='Congress', method='fetch_bills' ),
	Entry( name='congress_get_bill', category='government',
		description='Retrieve a specific congressional bill.', provider='Congress',
		method='fetch_bill' ), Entry( name='congress_list_laws', category='government',
	description='List laws in a Congress.', provider='Congress', method='fetch_laws' ),
	Entry( name='congress_get_law', category='government',
		description='Retrieve a specific law.', provider='Congress', method='fetch_law' ),
	Entry( name='congress_list_reports', category='government',
		description='List congressional reports.', provider='Congress', method='fetch_reports' ),
	Entry( name='congress_get_report', category='government',
		description='Retrieve a congressional report.', provider='Congress',
		method='fetch_report' ), Entry( name='govinfo_search', category='government',
	description='Search GovInfo publications.', provider='GovData', method='fetch_search' ),
	Entry( name='govinfo_get_package', category='government',
		description='Retrieve GovInfo package metadata.', provider='GovData',
		method='fetch_package_summary' ),
	Entry( name='govinfo_list_collection', category='government',
		description='List GovInfo collection packages.', provider='GovData',
		method='fetch_collection' ),
	Entry( name='census_get_variables', category='demographics',
		description='Retrieve Census dataset variables.', provider='CensusData',
		method='fetch_variables' ), Entry( name='census_get_data', category='demographics',
	description='Retrieve Census statistical data.', provider='CensusData', method='fetch_data' ),
	Entry( name='weather_current', category='weather',
		description='Retrieve current weather by coordinates.', provider='OpenWeather',
		method='fetch_current' ), Entry( name='weather_hourly_forecast', category='weather',
	description='Retrieve hourly weather forecast.', provider='OpenWeather',
	method='fetch_hourly' ), Entry( name='weather_daily_forecast', category='weather',
	description='Retrieve daily weather forecast.', provider='OpenWeather', method='fetch_daily' ),
	Entry( name='weather_historical', category='weather',
		description='Retrieve historical weather by location and ISO date.',
		provider='HistoricalWeather', method='fetch' ),
	Entry( name='google_weather_current', category='weather',
		description='Retrieve current weather by address.', provider='GoogleWeather',
		method='fetch_current' ), Entry( name='google_weather_alerts', category='weather',
	description='Retrieve weather alerts by address.', provider='GoogleWeather',
	method='fetch_alerts' ), Entry( name='geocode_location', category='geospatial',
	description='Resolve an address to coordinates.', provider='GoogleGeocoding',
	method='fetch_forward' ), Entry( name='geocode_reverse', category='geospatial',
	description='Resolve coordinates to an address.', provider='GoogleGeocoding',
	method='fetch_reverse' ), Entry( name='geocode_place', category='geospatial',
	description='Retrieve a place by identifier.', provider='GoogleGeocoding',
	method='fetch_place' ), Entry( name='usgs_search_earthquakes', category='earth',
	description='Search earthquake observations.', provider='USGSEarthquakes',
	method='fetch_search' ), Entry( name='usgs_get_earthquake_feed', category='earth',
	description='Retrieve an earthquake feed.', provider='USGSEarthquakes', method='fetch_feed' ),
	Entry( name='usgs_get_monitoring_locations', category='earth',
		description='Retrieve water monitoring locations.', provider='USGSWaterData',
		method='fetch_monitoring_locations' ),
	Entry( name='usgs_get_latest_daily_water', category='earth',
		description='Retrieve latest daily water observations.', provider='USGSWaterData',
		method='fetch_latest_daily' ),
	Entry( name='usgs_get_latest_continuous_water', category='earth',
		description='Retrieve latest continuous water observations.', provider='USGSWaterData',
		method='fetch_latest_continuous' ),
	Entry( name='nasa_get_natural_events', category='environment',
		description='Retrieve NASA natural events.', provider='EoNet', method='fetch_events' ),
	Entry( name='nasa_get_event_categories', category='environment',
		description='List NASA natural event categories.', provider='EoNet',
		method='fetch_categories' ),
	Entry( name='nasa_get_fire_hotspots', category='environment',
		description='Retrieve satellite fire hotspots.', provider='Firms', method='fetch_area' ),
	Entry( name='nasa_get_fireballs', category='astronomy',
		description='Retrieve fireball observations.', provider='NearbyObjects',
		method='fetch_fireballs' ),
	Entry( name='nasa_get_close_approaches', category='astronomy',
		description='Retrieve near-Earth object close approaches.', provider='NearbyObjects',
		method='fetch_close_approaches' ),
	Entry( name='nasa_get_dataset', category='science',
		description='Retrieve NASA open science dataset metadata.', provider='OpenScience',
		method='fetch_dataset' ),
	Entry( name='airnow_current_air_quality', category='environment',
		description='Retrieve current air quality by ZIP code.', provider='AirNow',
		method='fetch_current_zip' ),
	Entry( name='airnow_current_coordinates', category='environment',
		description='Retrieve current air quality by coordinates.', provider='AirNow',
		method='fetch_current_latlon' ),
	Entry( name='epa_get_environmental_data', category='environment',
		description='Retrieve EPA Envirofacts table data.', provider='EnviroFacts',
		method='fetch_table' ), Entry( name='epa_get_uv_index', category='environment',
	description='Retrieve daily UV index by ZIP code.', provider='UvIndex',
	method='fetch_daily_zip' ), Entry( name='noaa_get_station', category='earth',
	description='Retrieve NOAA station metadata.', provider='TidesAndCurrents',
	method='fetch_station' ), Entry( name='noaa_get_water_level', category='earth',
	description='Retrieve NOAA water levels.', provider='TidesAndCurrents',
	method='fetch_water_level' ), Entry( name='noaa_get_tide_predictions', category='earth',
	description='Retrieve NOAA tide predictions.', provider='TidesAndCurrents',
	method='fetch_tide_predictions' ),
	Entry( name='openaq_list_countries', category='environment',
		description='List OpenAQ countries.', provider='OpenAQ', method='fetch_countries' ),
	Entry( name='openaq_get_latest', category='environment',
		description='Retrieve latest air quality at a location.', provider='OpenAQ',
		method='fetch_latest' ), Entry( name='arxiv_search', category='research',
	description='Search arXiv research publications.', provider='ArXiv', method='fetch' ),
	Entry( name='wikipedia_search', category='research',
		description='Search Wikipedia documents.', provider='Wikipedia', method='fetch' ),
	Entry( name='archive_search', category='research',
		description='Search Internet Archive collections.', provider='InternetArchive',
		method='fetch' ), Entry( name='grokipedia_search', category='research',
	description='Search Grokipedia pages.', provider='Grokipedia', method='fetch_search' ),
	Entry( name='grokipedia_get_page', category='research',
		description='Retrieve a Grokipedia page.', provider='Grokipedia', method='fetch_page' ),
	Entry( name='who_list_indicators', category='health',
		description='List WHO health indicators.', provider='GlobalHealthData',
		method='fetch_indicator_registry' ),
	Entry( name='un_list_datasets', category='demographics',
		description='List United Nations datasets.', provider='UnitedNations',
		method='fetch_datasets' ),
	Entry( name='worldpop_list_catalog', category='demographics',
		description='List WorldPop datasets.', provider='WorldPopulation',
		method='fetch_catalog' ),
	Entry( name='web_fetch', category='web',
		description='Retrieve a public HTTP page using guarded retrieval.', provider='WebFetcher',
		method='fetch' ),)
