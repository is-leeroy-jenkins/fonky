"""Regression tests for provider credential isolation and valid empty results."""
from __future__ import annotations

import ast
import csv
import datetime as dt
import io
import inspect
import json
import re
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from unittest.mock import Mock, patch

import requests
from requests import Response
from fonky import config as cfg
from fonky.boogr import Error, Logger
from fonky.models import Result


def load_providers( ) -> Dict[ str, Any ]:
	"""Load actual provider definitions without unrelated optional dependencies."""
	path = Path( __file__ ).resolve( ).parents[ 1 ] / 'fetchers.py'
	module = ast.parse( path.read_text( encoding='utf-8' ) )
	names = ( 'Fetcher', 'Wikipedia', 'StarMap', 'GovData', 'Congress', 'AirNow', 'Firms', 'TheNews', 'GoogleSearch', 'GoogleGeocoding', 'SpaceWeather', 'OpenSky' )
	nodes = [ node for node in module.body if
		(isinstance( node, ast.FunctionDef ) and node.name == 'throw_if') or
		(isinstance( node, ast.ClassDef ) and node.name in names) ]
	unit = ast.Module( body=[ ast.ImportFrom( module='__future__',
		names=[ ast.alias( name='annotations' ) ], level=0 ), *nodes ], type_ignores=[ ] )
	ast.fix_missing_locations( unit )
	namespace = globals( ).copy( )
	namespace[ 'WikipediaRetriever' ] = Mock( )
	exec( compile( unit, str( path ), 'exec' ), namespace )
	return namespace


providers = load_providers( )


class ProviderCredentialTests( unittest.TestCase ):
	"""Verify request authentication remains intact while result metadata excludes keys."""

	def test_govdata_all_response_paths( self ) -> None:
		"""Protect search, package summary and collection metadata."""
		client = providers[ 'GovData' ]( )
		client.api_key = 'private-govinfo-key'
		response = Mock( )
		response.json.return_value = { 'results': [ ] }
		with patch.object( requests, 'post', return_value=response ) as post, patch.object( requests, 'get', return_value=response ) as get:
			search = client.fetch_search( 'budget' )
			self.assertEqual( post.call_args.kwargs[ 'params' ][ 'api_key' ], client.api_key )
			package = client.fetch_package_summary( 'TEST-PACKAGE' )
			self.assertEqual( get.call_args.kwargs[ 'params' ][ 'api_key' ], client.api_key )
			collection = client.fetch_collection( 'BILLS', '2026-01-01T00:00:00Z' )
			self.assertEqual( get.call_args.kwargs[ 'params' ][ 'api_key' ], client.api_key )
		for result in ( search, package, collection ):
			self.assertNotIn( client.api_key, json.dumps( result ) )
			self.assertIn( 'params', result )
		self.assertEqual( collection[ 'params' ][ 'pageSize' ], 10 )

	def test_congress_request_metadata( self ) -> None:
		"""Keep pagination metadata but omit the API key."""
		client = providers[ 'Congress' ]( )
		client.api_key = 'private-congress-key'
		response = Mock( )
		response.json.return_value = { 'congresses': [ ] }
		with patch.object( requests, 'get', return_value=response ) as get:
			result = client.fetch_congresses( )
		self.assertEqual( get.call_args.kwargs[ 'params' ][ 'api_key' ], client.api_key )
		self.assertNotIn( client.api_key, json.dumps( result ) )
		self.assertEqual( result[ 'params' ][ 'limit' ], 20 )

	def test_airnow_raw_and_packaged_metadata( self ) -> None:
		"""Preserve authentication and accept empty observations."""
		client = providers[ 'AirNow' ]( )
		client.api_key = 'private-airnow-key'
		response = Mock( )
		response.json.return_value = [ ]
		with patch.object( requests, 'get', return_value=response ) as get:
			raw = client.request( 'observation/zipCode/current/', { 'zipCode': '22201' } )
		result = client.package_response( )
		self.assertEqual( get.call_args.kwargs[ 'params' ][ 'API_KEY' ], client.api_key )
		for output in ( raw, result ):
			self.assertNotIn( client.api_key, json.dumps( output ) )
			self.assertEqual( output[ 'params' ][ 'zipCode' ], '22201' )
		self.assertEqual( result[ 'rows' ], [ ] )
		self.assertEqual( result[ 'summary' ][ 'count' ], 0 )

	def test_firms_area_and_availability( self ) -> None:
		"""Preserve authenticated URLs internally and redact both output paths."""
		client = providers[ 'Firms' ]( )
		client.map_key = 'private-firms-key'
		response = Mock( )
		response.text = 'latitude,longitude\n'
		with patch.object( requests, 'get', return_value=response ) as get:
			area = client.fetch_area( 'VIIRS_SNPP_NRT' )
			self.assertIn( client.map_key, get.call_args.kwargs[ 'url' ] )
			available = client.fetch_data_availability( )
			self.assertIn( client.map_key, get.call_args.kwargs[ 'url' ] )
			raw = client.request_csv( client.url )
		for output in ( area, available, raw ):
			self.assertNotIn( client.map_key, json.dumps( output ) )
			self.assertIn( '[REDACTED]', output[ 'url' ] )
		self.assertEqual( area[ 'rows' ], [ ] )
		self.assertEqual( available[ 'summary' ][ 'count' ], 0 )
		self.assertEqual( client.csv_to_rows( '' ), [ ] )


class ConstructorCredentialTests( unittest.TestCase ):
	"""Verify provider and adapter interfaces use constructor-owned authentication."""

	def test_provider_signatures_exclude_credentials( self ) -> None:
		"""Check public provider methods do not accept runtime credential overrides."""
		for name in ( 'TheNews', 'GoogleSearch', 'GoogleGeocoding', 'SpaceWeather', 'OpenSky' ):
			for method, value in vars( providers[ name ] ).items( ):
				if method.startswith( '__' ) or not inspect.isfunction( value ):
					continue
				with self.subTest( provider=name, method=method ):
					self.assertTrue( { 'api_key', 'cse_id', 'client_id', 'client_secret' }.isdisjoint(
						inspect.signature( value ).parameters ) )

	def test_adapter_signatures_and_forwarding( self ) -> None:
		"""Inspect all six adapter definitions and their forwarded keyword arguments."""
		root = Path( __file__ ).resolve( ).parents[ 1 ]
		names = { 'fetch_news', 'fetch_cse_search', 'fetch_google_geocoding',
			'fetch_space_weather', 'fetch_open_sky' }
		credentials = { 'api_key', 'cse_id', 'client_id', 'client_secret' }
		for provider in ( 'gpt', 'gemini', 'grok', 'claude', 'mistral', 'langchain' ):
			tree = ast.parse( (root / provider / 'tools.py').read_text( encoding='utf-8' ) )
			functions = [ node for node in tree.body if isinstance( node, ast.FunctionDef )
				and node.name in names ]
			self.assertEqual( { node.name for node in functions }, names )
			for node in functions:
				self.assertTrue( credentials.isdisjoint(
					arg.arg for arg in node.args.args + node.args.kwonlyargs ) )
				self.assertTrue( credentials.isdisjoint(
					item.arg for item in ast.walk( node ) if isinstance( item, ast.keyword ) ) )

	def test_geocoding_preserves_query_and_hides_key( self ) -> None:
		"""Send all three geocoding selectors and keep API keys out of result metadata."""
		with patch.object( cfg, 'GOOGLE_API_KEY', 'configured-google-key' ):
			client = providers[ 'GoogleGeocoding' ]( )
		response = Mock( )
		response.json.return_value = { 'status': 'ZERO_RESULTS', 'results': [ ] }
		with patch.object( requests, 'get', return_value=response ) as get:
			for mode, arguments, field in (
				( 'forward', { 'query': 'Arlington' }, 'address' ),
				( 'reverse', { 'latitude': 38.9, 'longitude': -77.1 }, 'latlng' ),
				( 'place', { 'place_id': 'test-place' }, 'place_id' ) ):
				result = client.fetch( mode=mode, **arguments )
				self.assertIn( field, get.call_args.kwargs[ 'params' ] )
				self.assertEqual( get.call_args.kwargs[ 'params' ][ 'key' ], 'configured-google-key' )
				self.assertNotIn( 'key', result[ 'params' ] )
				self.assertIn( field, result[ 'params' ] )

	def test_configured_news_search_and_donki_credentials( self ) -> None:
		"""Verify configured credentials reach the respective authenticated requests."""
		response = Mock( )
		response.json.return_value = { }
		with patch.object( cfg, 'THENEWS_API_KEY', 'configured-news-key' ), patch.object( cfg, 'GOOGLE_API_KEY', 'configured-google-key' ), patch.object( cfg, 'GOOGLE_CSE_ID', 'configured-cse' ), patch.object( cfg, 'NASA_API_KEY', 'configured-nasa-key' ):
			news = providers[ 'TheNews' ]( )
			search = providers[ 'GoogleSearch' ]( )
			weather = providers[ 'SpaceWeather' ]( )
		with patch.object( requests, 'get', return_value=response ) as get:
			news.fetch( query='budget' )
			self.assertEqual( get.call_args.kwargs[ 'params' ][ 'api_token' ], 'configured-news-key' )
			search.fetch( 'budget' )
			self.assertEqual( get.call_args.kwargs[ 'params' ][ 'key' ], 'configured-google-key' )
			self.assertEqual( get.call_args.kwargs[ 'params' ][ 'cx' ], 'configured-cse' )
			weather.fetch( start_date='2025-01-01', end_date='2025-01-02' )
			self.assertEqual( get.call_args.kwargs[ 'params' ][ 'api_key' ], 'configured-nasa-key' )

	def test_opensky_request_retains_constructor_credentials( self ) -> None:
		"""Verify request authentication uses constructor state without reloading configuration."""
		with patch.object( cfg, 'OPENSKY_API_CLIENT_ID', 'configured-client' ), patch.object( cfg, 'OPENSKY_API_CLIENT_SECRET', 'configured-secret' ):
			client = providers[ 'OpenSky' ]( )
		token = Mock( )
		token.json.return_value = { 'access_token': 'test-access-token' }
		response = Mock( )
		response.json.return_value = { 'states': [ ] }
		with patch.object( requests, 'post', return_value=token ) as post, patch.object( requests, 'get', return_value=response ) as get:
			client.request( '/states/all' )
		self.assertEqual( post.call_args.kwargs[ 'data' ][ 'client_id' ], 'configured-client' )
		self.assertEqual( post.call_args.kwargs[ 'data' ][ 'client_secret' ], 'configured-secret' )
		self.assertEqual( get.call_args.kwargs[ 'headers' ][ 'Authorization' ], 'Bearer test-access-token' )

	def test_wikipedia_sdk_options_and_defaults( self ) -> None:
		"""Verify SDK result count, empty results and nonpersistent overrides."""
		client = providers[ 'Wikipedia' ]( )
		retriever = providers[ 'WikipediaRetriever' ]
		retriever.reset_mock( )
		retriever.return_value.invoke.return_value = [ ]
		self.assertEqual( client.fetch( 'budget', language='fr', max_documents=12, include_metadata=True ), [ ] )
		retriever.assert_called_once_with( lang='fr', top_k_results=12, load_all_available_meta=True )
		retriever.return_value.invoke.assert_called_once_with( input='budget' )
		retriever.reset_mock( )
		client.fetch( 'budget' )
		retriever.assert_called_once_with( lang='en', top_k_results=5, load_all_available_meta=False )

	def test_wikipedia_invalid_options( self ) -> None:
		"""Reject invalid retrieval settings before constructing the SDK client."""
		client = providers[ 'Wikipedia' ]( )
		retriever = providers[ 'WikipediaRetriever' ]
		retriever.reset_mock( )
		with patch.object( Logger, 'write' ):
			for options in ( { 'max_documents': 0 }, { 'max_documents': 301 },
				{ 'max_documents': True }, { 'language': '' }, { 'include_metadata': 1 } ):
				with self.subTest( options=options ), self.assertRaises( Error ):
					client.fetch( 'budget', **options )
		retriever.assert_not_called( )

	def test_news_invalid_pagination_and_headlines( self ) -> None:
		"""Reject invalid numeric and Boolean arguments before making a request."""
		with patch.object( cfg, 'THENEWS_API_KEY', 'configured-news-key' ):
			client = providers[ 'TheNews' ]( )
		with patch.object( requests, 'get' ) as get, patch.object( Logger, 'write' ):
			for options in ( { 'limit': 0 }, { 'limit': True }, { 'page': 0 },
				{ 'page': 1.5 }, { 'time': False }, { 'endpoint': '' },
				{ 'endpoint': 'headlines', 'headlines_per_category': 11 },
				{ 'endpoint': 'headlines', 'include_similar': 'false' } ):
				with self.subTest( options=options ), self.assertRaises( Error ):
					client.fetch( **options )
			get.assert_not_called( )

	def test_starmap_invalid_zoom( self ) -> None:
		"""Reject out-of-range zoom across all three public retrieval methods."""
		client = providers[ 'StarMap' ]( )
		with patch.object( requests, 'get' ) as get:
			for zoom in ( 0, 19, True, 1.5 ):
				with self.subTest( zoom=zoom ):
					with self.assertRaises( Error ):
						client.fetch_object_link( 'Sirius', zoom=zoom )
					with self.assertRaises( Error ):
						client.fetch_coordinate_link( 1.0, 2.0, zoom=zoom )
					with self.assertRaises( Error ):
						client.fetch_snapshot( 1.0, 2.0, zoom=zoom )
			get.assert_not_called( )

	def test_argument_guards_do_not_use_conditional_substitution( self ) -> None:
		"""Reject conditional argument substitution in production throw_if calls."""
		root = Path( __file__ ).resolve( ).parents[ 1 ]
		paths = list( root.glob( '*.py' ) )
		for provider in ( 'gpt', 'gemini', 'grok', 'claude', 'mistral', 'langchain' ):
			paths.extend( (root / provider).rglob( '*.py' ) )
		for path in paths:
			tree = ast.parse( path.read_text( encoding='utf-8' ) )
			for node in ast.walk( tree ):
				if isinstance( node, ast.Call ) and isinstance( node.func, ast.Name ) and node.func.id == 'throw_if':
					with self.subTest( file=str( path.relative_to( root ) ), line=node.lineno ):
						self.assertFalse( any( isinstance( child, ast.IfExp )
							for argument in node.args for child in ast.walk( argument ) ) )
						self.assertFalse( any( isinstance( child, ast.IfExp )
							for keyword in node.keywords for child in ast.walk( keyword.value ) ) )


if __name__ == '__main__':
	unittest.main( )
