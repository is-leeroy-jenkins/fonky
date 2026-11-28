"""Regression tests for provider credential isolation and valid empty results."""
from __future__ import annotations

import ast
import csv
import datetime as dt
import io
import json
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
	names = ( 'Fetcher', 'GovData', 'Congress', 'AirNow', 'Firms' )
	nodes = [ node for node in module.body if
		(isinstance( node, ast.FunctionDef ) and node.name == 'throw_if') or
		(isinstance( node, ast.ClassDef ) and node.name in names) ]
	unit = ast.Module( body=[ ast.ImportFrom( module='__future__',
		names=[ ast.alias( name='annotations' ) ], level=0 ), *nodes ], type_ignores=[ ] )
	ast.fix_missing_locations( unit )
	namespace = globals( ).copy( )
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


if __name__ == '__main__':
	unittest.main( )
