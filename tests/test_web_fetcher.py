"""Regression tests for WebFetcher request, extraction, and schema contracts."""
from __future__ import annotations

import ast
import re
import urllib.parse
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional, Pattern, Tuple
from unittest.mock import Mock, patch
from bs4 import BeautifulSoup
import requests
from requests import Response
from fonky import config as cfg
from fonky.boogr import Error, Logger
from fonky.models import Result


def load_web_fetcher( ) -> type:
	"""Load the original class definitions without unrelated provider dependencies."""
	path = Path( __file__ ).resolve( ).parents[ 1 ] / 'fetchers.py'
	module = ast.parse( path.read_text( encoding='utf-8' ) )
	nodes = [ node for node in module.body if
		(isinstance( node, ast.FunctionDef ) and node.name == 'throw_if') or
		(isinstance( node, ast.ClassDef ) and node.name in ( 'Fetcher', 'WebFetcher' )) ]
	unit = ast.Module( body=[ ast.ImportFrom( module='__future__',
		names=[ ast.alias( name='annotations' ) ], level=0 ), *nodes ], type_ignores=[ ] )
	ast.fix_missing_locations( unit )
	namespace = globals( ).copy( )
	exec( compile( unit, str( path ), 'exec' ), namespace )
	return namespace[ 'WebFetcher' ]


WebFetcher = load_web_fetcher( )


class WebFetcherTests( unittest.TestCase ):
	"""Verify deterministic web retrieval and extraction behavior."""

	def test_invalid_requests_do_not_reach_network( self ) -> None:
		"""Reject invalid URL and timeout values before invoking Requests."""
		client = WebFetcher( )
		for url, timeout in ( ( 'file:///etc/passwd', 10 ), ( 'https://', 10 ),
			( 'https://user:secret@example.org', 10 ), ( ' https://example.org', 10 ),
			( 'https://example.org', None ), ( 'https://example.org', False ),
			( 'https://example.org', -1 ), ( 'https://example.org', 0 ) ):
			with self.subTest( url=url, timeout=timeout ):
				with patch.object( requests, 'get' ) as request, patch.object( Logger, 'write' ):
					with self.assertRaises( Error ):
						client.fetch( url, timeout )
					request.assert_not_called( )

	def test_successful_request_preserves_result( self ) -> None:
		"""Verify the existing Requests arguments and Result contract."""
		client = WebFetcher( )
		response = Response( )
		response.url = 'https://example.org/'
		response.status_code = 200
		response._content = b'<html><title>Example</title></html>'
		with patch.object( requests, 'get', return_value=response ) as request:
			result = client.fetch( 'https://example.org/', 5 )
		request.assert_called_once_with( url=client.url, headers=client.headers, timeout=5 )
		self.assertIs( result.response, response )

	def test_empty_document_and_extractions( self ) -> None:
		"""Verify empty documents and absent elements do not raise exceptions."""
		client = WebFetcher( )
		self.assertEqual( client.html_to_text( '' ), '' )
		self.assertEqual( client.extract_title( '' ), '' )
		self.assertEqual( client.coerce_items( None ), [ ] )
		self.assertEqual( client.coerce_items( [ ] ), [ ] )
		self.assertEqual( client.extract_links( 'https://example.org', '' ), [ ] )
		self.assertEqual( client.extract_structured_data( 'https://example.org', '',
			[ 'scrape_paragraphs', 'scrape_images' ] ), { 'Paragraphs': [ ], 'Images': [ ] } )

	def test_links_are_resolved_and_deduplicated( self ) -> None:
		"""Verify relative URLs, fragments and duplicate hyperlinks."""
		client = WebFetcher( )
		html = '<a href="/a#one">A</a><a href="/a#two">B</a><a href="mailto:x@y">C</a>'
		self.assertEqual( client.extract_structured_data( 'https://example.org', html,
			[ 'scrape_hyperlinks' ] ), { 'Hyperlinks': [ 'https://example.org/a' ] } )

	def test_invalid_extraction_method_and_limit( self ) -> None:
		"""Reject unsupported extraction selectors and negative character limits."""
		client = WebFetcher( )
		with patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.extract_structured_data( 'https://example.org', '', [ 'unknown' ] )
			with self.assertRaises( Error ):
				client.truncate_text( 'abc', -1 )
		self.assertEqual( client.truncate_text( '', 0 ), '' )

	def test_domain_comparison_uses_hostname( self ) -> None:
		"""Verify port variations preserve hostname equality."""
		client = WebFetcher( )
		self.assertTrue( client.same_domain( 'https://example.org:443', 'https://example.org' ) )
		self.assertFalse( client.same_domain( 'https://example.org', 'https://other.org' ) )

	def test_parameterless_schema( self ) -> None:
		"""Accept empty properties and an empty required list."""
		client = WebFetcher( )
		schema = client.create_schema( 'ping', 'web', 'Check availability.', { } )
		self.assertEqual( schema[ 'parameters' ], { 'type': 'object', 'properties': { }, 'required': [ ] } )
		with patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.create_schema( 'ping', 'web', 'Check availability.', { }, [ 'missing' ] )


if __name__ == '__main__':
	unittest.main( )
