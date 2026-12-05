"""Regression tests for credential-safe diagnostics and SQLite logging."""
from __future__ import annotations

import importlib
import importlib.util
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PACKAGE_PATH = Path( __file__ ).resolve( ).parents[ 1 ]
PACKAGE_SPEC = importlib.util.spec_from_file_location(
    'fonky', PACKAGE_PATH / '__init__.py', submodule_search_locations=[ str( PACKAGE_PATH ) ] )
if 'fonky' not in sys.modules:
    package = importlib.util.module_from_spec( PACKAGE_SPEC )
    sys.modules[ 'fonky' ] = package
    PACKAGE_SPEC.loader.exec_module( package )
boogr = importlib.import_module( 'fonky.boogr' )
cfg = importlib.import_module( 'fonky.config' )


class DiagnosticTests( unittest.TestCase ):
	"""Verify redaction, original exception retention, and logging behavior."""

	def test_configured_and_encoded_credentials( self ) -> None:
		"""Verify both raw and encoded configured secrets are redacted."""
		with patch.object( cfg, 'NASA_API_KEY', 'secret+value' ):
			text = boogr.redact_credentials( 'raw secret+value; encoded secret%2Bvalue' )
		self.assertNotIn( 'secret+value', text )
		self.assertNotIn( 'secret%2Bvalue', text )
		self.assertIn( '[REDACTED]', text )

	def test_recognizable_credentials( self ) -> None:
		"""Verify recognizable query parameters, tokens and FIRMS paths are redacted."""
		text = boogr.redact_credentials(
			'https://example.org/?api_key=query-secret&key=google-secret&x=1 Bearer bearer-secret '
			'https://firms.modaps.eosdis.nasa.gov/api/area/csv/map-secret/VIIRS/1' )
		for secret in ( 'query-secret', 'google-secret', 'bearer-secret', 'map-secret' ):
			self.assertNotIn( secret, text )
		self.assertIn( 'x=1', text )
		self.assertIn( 'VIIRS/1', text )

	def test_error_and_logger_preserve_diagnostics_without_secrets( self ) -> None:
		"""Verify the raw exception is retained but stored diagnostics are redacted once."""
		raw = ValueError( 'Invalid request api_key=private-value' )
		error = boogr.Error( raw, cause='Test', module='tests', method='test' )
		self.assertIs( error.exception, raw )
		self.assertNotIn( 'private-value', str( error ) )
		self.assertIn( 'ValueError', str( error ) )
		with tempfile.TemporaryDirectory( ) as directory:
			path = str( Path( directory ) / 'exceptions.db' )
			with patch.object( cfg, 'LOG_PATH', path ), patch.object( cfg, 'LOG_FILE', 'Exceptions' ):
				boogr.Logger( ).write( error )
				boogr.Logger( ).write( error )
			with sqlite3.connect( path ) as connection:
				rows = connection.execute( 'SELECT message, info, trace FROM Exceptions' ).fetchall( )
			self.assertEqual( len( rows ), 1 )
			self.assertNotIn( 'private-value', str( rows ) )
			self.assertTrue( error.logged )

	def test_unconfigured_api_token_redaction( self ) -> None:
		"""Protect provider API token parameters without a configured secret."""
		text = boogr.redact_credentials( 'https://example.org/?api_token=unknown-secret&page=1' )
		self.assertNotIn( 'unknown-secret', text )
		self.assertIn( 'page=1', text )

	def test_configuration_argument_validation( self ) -> None:
		"""Reject invalid caller arguments while retaining environment fallback."""
		for operation, default in ( (cfg.get_bool, False), (cfg.get_int, 0),
			(cfg.get_float, 0.0), (cfg.get_path, Path( '.' )) ):
			with self.subTest( operation=operation.__name__ ):
				with self.assertRaises( ValueError ):
					operation( ' ', default )
				with self.assertRaises( ValueError ):
					operation( 'FONKY_TEST_INVALID_DEFAULT', None )
		with self.assertRaises( ValueError ):
			cfg.get_text( ' ', '' )
		with patch.dict( 'os.environ', { 'FONKY_TEST_EMPTY_TEXT': '' } ):
			self.assertEqual( cfg.get_text( 'FONKY_TEST_EMPTY_TEXT', '' ), '' )
		with patch.dict( 'os.environ', { 'FONKY_TEST_INTEGER': 'invalid' } ):
			self.assertEqual( cfg.get_int( 'FONKY_TEST_INTEGER', 0 ), 0 )
		cfg.throw_if( 'zero', 0 )
		cfg.throw_if( 'false', False )

	def test_logger_quoted_table_name( self ) -> None:
		"""Persist diagnostics to a configured table whose name contains spaces."""
		with tempfile.TemporaryDirectory( ) as directory:
			path = str( Path( directory ) / 'exceptions.db' )
			error = boogr.Error( ValueError( 'example' ) )
			with patch.object( cfg, 'LOG_PATH', path ), patch.object( cfg, 'LOG_FILE', 'Test Errors' ):
				boogr.Logger( ).write( error )
			with sqlite3.connect( path ) as connection:
				self.assertEqual( connection.execute( 'SELECT count(*) FROM "Test Errors"' ).fetchone( )[0], 1 )
			self.assertTrue( error.logged )


if __name__ == '__main__':
	unittest.main( )
