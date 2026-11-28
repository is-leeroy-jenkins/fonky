"""Regression tests for WebFetcher request, extraction, and schema contracts."""
from __future__ import annotations

import ast
import ipaddress
import socket
import datetime as dt
import time
import re
import urllib.parse
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional, Pattern, Tuple
from unittest.mock import Mock, MagicMock, patch
from bs4 import BeautifulSoup
import requests
from requests import Response
from requests.adapters import HTTPAdapter
from fonky import config as cfg
from fonky.boogr import Error, Logger
from fonky.models import Result


def load_web_fetcher( ) -> Tuple[ type, type ]:
	"""Load the original class definitions without unrelated provider dependencies."""
	path = Path( __file__ ).resolve( ).parents[ 1 ] / 'fetchers.py'
	module = ast.parse( path.read_text( encoding='utf-8' ) )
	nodes = [ node for node in module.body if
		(isinstance( node, ast.FunctionDef ) and node.name == 'throw_if') or
		(isinstance( node, ast.ClassDef ) and node.name in ( 'Fetcher', 'WebFetcher', 'WebCrawler' )) ]
	unit = ast.Module( body=[ ast.ImportFrom( module='__future__',
		names=[ ast.alias( name='annotations' ) ], level=0 ), *nodes ], type_ignores=[ ] )
	ast.fix_missing_locations( unit )
	namespace = globals( ).copy( )
	namespace[ 'sync_playwright' ] = MagicMock( )
	exec( compile( unit, str( path ), 'exec' ), namespace )
	return namespace[ 'WebFetcher' ], namespace[ 'WebCrawler' ]


WebFetcher, WebCrawler = load_web_fetcher( )


class WebFetcherTests( unittest.TestCase ):
	"""Verify deterministic web retrieval and extraction behavior."""

	def test_invalid_requests_do_not_reach_network( self ) -> None:
		"""Reject invalid URL and timeout values before invoking Requests."""
		client = WebFetcher( )
		client.allow_private_network = True
		for url, timeout in ( ( 'file:///etc/passwd', 10 ), ( 'https://', 10 ),
			( 'https://user:secret@example.org', 10 ), ( ' https://example.org', 10 ),
			( 'https://example.org', None ), ( 'https://example.org', False ),
			( 'https://example.org', -1 ), ( 'https://example.org', 0 ) ):
			with self.subTest( url=url, timeout=timeout ):
				with patch.object( HTTPAdapter, 'send' ) as request, patch.object( Logger, 'write' ):
					with self.assertRaises( Error ):
						client.fetch( url, timeout )
					request.assert_not_called( )

	def test_successful_request_preserves_result( self ) -> None:
		"""Verify the existing Requests arguments and Result contract."""
		client = WebFetcher( )
		client.allow_private_network = True
		response = Response( )
		response.url = 'https://example.org/'
		response.status_code = 200
		response._content_consumed = True
		response._content = b'<html><title>Example</title></html>'
		with patch.object( HTTPAdapter, 'send', return_value=response ) as request:
			result = client.fetch( 'https://example.org/', 5 )
		request.assert_called_once( )
		self.assertEqual( request.call_args.args[ 0 ].url, client.url )
		self.assertEqual( request.call_args.kwargs[ 'timeout' ], 5 )
		self.assertTrue( request.call_args.kwargs[ 'stream' ] )
		self.assertIs( result.response, response )

	def test_empty_document_and_extractions( self ) -> None:
		"""Verify empty documents and absent elements do not raise exceptions."""
		client = WebFetcher( )
		client.allow_private_network = True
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
		client.allow_private_network = True
		html = '<a href="/a#one">A</a><a href="/a#two">B</a><a href="mailto:x@y">C</a>'
		self.assertEqual( client.extract_structured_data( 'https://example.org', html,
			[ 'scrape_hyperlinks' ] ), { 'Hyperlinks': [ 'https://example.org/a' ] } )

	def test_invalid_extraction_method_and_limit( self ) -> None:
		"""Reject unsupported extraction selectors and negative character limits."""
		client = WebFetcher( )
		client.allow_private_network = True
		with patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.extract_structured_data( 'https://example.org', '', [ 'unknown' ] )
			with self.assertRaises( Error ):
				client.truncate_text( 'abc', -1 )
		self.assertEqual( client.truncate_text( '', 0 ), '' )

	def test_domain_comparison_uses_hostname( self ) -> None:
		"""Verify port variations preserve hostname equality."""
		client = WebFetcher( )
		client.allow_private_network = True
		self.assertTrue( client.same_domain( 'https://example.org:443', 'https://example.org' ) )
		self.assertFalse( client.same_domain( 'https://example.org', 'https://other.org' ) )

	def test_parameterless_schema( self ) -> None:
		"""Accept empty properties and an empty required list."""
		client = WebFetcher( )
		client.allow_private_network = True
		schema = client.create_schema( 'ping', 'web', 'Check availability.', { } )
		self.assertEqual( schema[ 'parameters' ], { 'type': 'object', 'properties': { }, 'required': [ ] } )
		with patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.create_schema( 'ping', 'web', 'Check availability.', { }, [ 'missing' ] )


class WebCrawlerTests( unittest.TestCase ):
	"""Verify crawler resource arguments, browser state, and traversal ordering."""

	def test_headers_are_not_mutated( self ) -> None:
		"""Preserve caller-owned headers and case-insensitive user-agent names."""
		headers = { 'accept': 'text/html' }
		client = WebCrawler( headers=headers )
		self.assertNotIn( 'User-Agent', headers )
		self.assertEqual( client.headers[ 'User-Agent' ], cfg.AGENTS )
		client = WebCrawler( headers={ 'user-agent': 'custom-agent' } )
		self.assertNotIn( 'User-Agent', client.headers )

	def test_invalid_crawl_limits( self ) -> None:
		"""Reject invalid traversal limits before retrieving any page."""
		client = WebCrawler( )
		client.allow_private_network = True
		with patch.object( Logger, 'write' ), patch.object( client, 'scrape_page' ) as scrape:
			for arguments in ( { 'max_depth': -1 }, { 'max_pages': 0 },
				{ 'delay_seconds': float( 'nan' ) }, { 'request_timeout': False },
				{ 'max_bytes': -1 }, { 'recursive': 1 } ):
				with self.subTest( arguments=arguments ):
					with self.assertRaises( Error ):
						client.crawl( 'https://example.org/', **arguments )
			scrape.assert_not_called( )

	def test_recursive_delay_and_order( self ) -> None:
		"""Apply the delay between actual fetches and preserve traversal order."""
		client = WebCrawler( )
		client.allow_private_network = True
		first = 'https://example.org/'
		second = 'https://example.org/next'
		pages = [ { 'links_discovered': [ second ], 'errors': [ ], 'content_bytes': 1 },
			{ 'links_discovered': [ first ], 'errors': [ ], 'content_bytes': 2 } ]
		with patch.object( client, 'scrape_page', side_effect=pages ), patch.object( time, 'sleep' ) as sleep:
			result = client.crawl( first, recursive=True, max_pages=2, delay_seconds=0.25 )
		sleep.assert_called_once_with( 0.25 )
		self.assertEqual( result[ 'summary' ][ 'visited_urls' ], [ first, second ] )
		self.assertEqual( result[ 'summary' ][ 'total_content_bytes' ], 3 )

	def test_browser_cleanup_on_navigation_failure( self ) -> None:
		"""Close the browser when navigation raises an exception."""
		client = WebCrawler( use_playwright=True )
		client.allow_browser = True
		client.allow_private_network = True
		playwright = WebCrawler.render_with_playwright.__globals__[ 'sync_playwright' ]
		browser = playwright.return_value.__enter__.return_value.chromium.launch.return_value
		page = browser.new_page.return_value
		page.goto.side_effect = RuntimeError( 'Navigation failed' )
		try:
			with patch.object( Logger, 'write' ):
				with self.assertRaises( Error ):
					client.fetch( 'https://example.org/' )
			browser.close.assert_called_once( )
			self.assertIsNone( client.result )
			self.assertIsNone( client.response )
		finally:
			page.goto.side_effect = None
			playwright.reset_mock( )

	def test_final_url_and_actual_status( self ) -> None:
		"""Resolve links against the final HTTP response URL."""
		client = WebCrawler( )
		client.allow_private_network = True
		response = Response( )
		response.url = 'https://example.org/final/'
		response.status_code = 200
		response.encoding = 'utf-8'
		response._content_consumed = True
		response._content = b'<a href="next">Next</a>'
		with patch.object( HTTPAdapter, 'send', return_value=response ):
			result = client.scrape_page( 'https://example.org/start' )
		self.assertEqual( result[ 'url' ], response.url )
		self.assertEqual( result[ 'status_code' ], 200 )
		self.assertEqual( result[ 'links_discovered' ], [ 'https://example.org/final/next' ] )


class WebSecurityTests( unittest.TestCase ):
	"""Verify application-level network and body-size policies."""

	def test_private_dns_destination_rejected( self ) -> None:
		"""Reject a nonpublic DNS result before opening an HTTP connection."""
		client = WebFetcher( )
		address = ( socket.AF_INET, socket.SOCK_STREAM, 6, '', ( '127.0.0.1', 443 ) )
		with patch.object( socket, 'getaddrinfo', return_value=[ address ] ), patch.object( HTTPAdapter, 'send' ) as send, patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.fetch( 'https://example.org/' )
			send.assert_not_called( )

	def test_redirect_destination_rejected( self ) -> None:
		"""Reject a redirect to a private address before issuing another request."""
		client = WebFetcher( )
		public = ( socket.AF_INET, socket.SOCK_STREAM, 6, '', ( '8.8.8.8', 443 ) )
		private = ( socket.AF_INET, socket.SOCK_STREAM, 6, '', ( '127.0.0.1', 443 ) )
		response = Response( )
		response.status_code = 302
		response.url = 'https://example.org/'
		response.headers[ 'Location' ] = 'http://127.0.0.1/'
		response._content = b''
		response._content_consumed = True
		with patch.object( socket, 'getaddrinfo', side_effect=[ [ public ], [ private ] ] ), patch.object( HTTPAdapter, 'send', return_value=response ) as send, patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.fetch( response.url )
			send.assert_called_once( )

	def test_body_limit_rejects_before_parsing( self ) -> None:
		"""Reject decoded response content exceeding the deployment limit."""
		client = WebFetcher( )
		client.allow_private_network = True
		client.max_response_bytes = 4
		response = Response( )
		response.status_code = 200
		response.url = 'https://example.org/'
		response._content = b'12345'
		response._content_consumed = True
		with patch.object( HTTPAdapter, 'send', return_value=response ), patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.fetch( response.url )
		self.assertIsNone( client.soup )
		self.assertIsNone( client.result )

	def test_browser_requires_deployment_permission( self ) -> None:
		"""Reject browser execution unless explicitly enabled by the deployment."""
		client = WebCrawler( use_playwright=True )
		client.allow_browser = False
		with patch.object( Logger, 'write' ):
			with self.assertRaises( Error ):
				client.render_with_playwright( 'https://example.org/' )


if __name__ == '__main__':
	unittest.main( )
