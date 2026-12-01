"""Regression coverage for Fonky's reusable Agent Skills.

Purpose:
    Verifies skill profile integrity, explicit selection, CLI dispatch, and
    provider mappings without making live provider requests.

Copyright (c) 2026 Terry Eppler.
Licensed under the MIT License. See LICENSE.txt in the Fonky repository.
"""
from __future__ import annotations

import ast
import io
import json
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from importlib.resources import files
from pathlib import Path
from unittest.mock import patch

from fonky.boogr import Error, Logger
from fonky.models import ToolDef
from fonky.monky import Catalog, Registry
from fonky.skittles import SKILL_TOOLS, create_registry
from fonky.skittles.runner import main


class SkittlesTests( unittest.TestCase ):
	"""Verify skill metadata, selection, and execution contracts.

	Attributes:
	    None: Tests create independent local fixtures.
	"""

	def test_profiles_and_resources( self ) -> None:
		"""Verify each profile matches its bundled skill and catalog entries."""
		catalog = Catalog( )
		root = files( 'fonky.skittles' )
		expected = { 'legislative-research', 'environmental-analysis',
			'meteorological-analysis', 'geospatial-research',
			'scientific-research', 'demographic-analysis' }
		self.assertEqual( set( SKILL_TOOLS ), expected )
		for skill, names in SKILL_TOOLS.items( ):
			with self.subTest( skill=skill ):
				self.assertTrue( names )
				self.assertEqual( len( names ), len( set( names ) ) )
				bundle = root.joinpath( skill )
				document = bundle.joinpath( 'SKILL.md' ).read_text( encoding='utf-8' )
				self.assertTrue( document.startswith( f'---\nname: {skill}\n' ) )
				listed = [ line.split( '`' )[ 1 ] for line in document.splitlines( )
					if line.startswith( '- `' ) ]
				self.assertEqual( listed, list( names ) )
				self.assertTrue( bundle.joinpath( 'references', 'providers.md' ).is_file( ) )
				script = bundle.joinpath( 'scripts', 'run.py' ).read_text( encoding='utf-8' )
				ast.parse( script )
				self.assertIn( f"main( '{skill}' )", script )
				for name in names:
					self.assertEqual( catalog.get_entry( name ).name, name )

	def test_provider_bindings( self ) -> None:
		"""Verify every bundled tool resolves to a declared fetcher method."""
		source = Path( __file__ ).resolve( ).parents[ 1 ] / 'fetchers.py'
		tree = ast.parse( source.read_text( encoding='utf-8-sig' ) )
		classes = { node.name: { member.name for member in node.body
			if isinstance( member, ast.FunctionDef ) } for node in tree.body
			if isinstance( node, ast.ClassDef ) }
		catalog = Catalog( )
		for names in SKILL_TOOLS.values( ):
			for name in names:
				entry = catalog.get_entry( name )
				self.assertIn( entry.provider, classes )
				self.assertIn( entry.method, classes[ entry.provider ] )

	def test_explicit_selection( self ) -> None:
		"""Verify empty, independent, and unauthorized selections."""
		with patch( 'fonky.monky.import_module' ) as import_module, patch.object( Logger, 'write' ):
			first = create_registry( 'legislative-research', [ 'congress_get_bill' ] )
			second = create_registry( 'legislative-research', [ ] )
			self.assertEqual( first.names, [ 'congress_get_bill' ] )
			self.assertEqual( second.names, [ ] )
			with self.assertRaises( Error ):
				create_registry( 'unknown', [ ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative-research', [ 'weather_current' ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative-research', [ 'congress_get_bill', 'congress_get_bill' ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative-research', 'congress_get_bill' )
			self.assertFalse( second.execute( 'congress_get_bill', { } )[ 'ok' ] )
			import_module.assert_not_called( )

	def test_registry_dispatch( self ) -> None:
		"""Verify actual Registry execution with a controlled callable."""
		def fetch_bill( congress: int, bill_type: str, bill_number: int ) -> dict:
			"""Return a deterministic provider response.

			Purpose:
			    Supplies an offline provider result for registry testing.

			Args:
			    congress (int): Congress number.
			    bill_type (str): Legislative instrument type.
			    bill_number (int): Legislative instrument number.

			Returns:
			    dict: Supplied identifiers.
			"""
			return { 'congress': congress, 'bill_type': bill_type, 'bill_number': bill_number }

		tool = ToolDef.from_callable( fetch_bill, name='congress_get_bill', strict=False )
		registry = create_registry( 'legislative-research', [ 'congress_get_bill' ] )
		with patch.object( Catalog, 'get_tool', return_value=tool ), patch.object( Logger, 'write' ):
			result = registry.execute( 'congress_get_bill',
				{ 'congress': 119, 'bill_type': 'hr', 'bill_number': 1 } )
			self.assertTrue( result[ 'ok' ] )
			self.assertEqual( result[ 'data' ][ 'congress' ], 119 )
			self.assertFalse( registry.execute( 'congress_get_bill', { } )[ 'ok' ] )

	def test_cli_dispatch( self ) -> None:
		"""Verify CLI dispatch, error status, and out-of-profile rejection."""
		skill = 'legislative-research'
		tool = 'congress_get_bill'
		arguments = { 'congress': 119, 'bill_type': 'hr', 'bill_number': 1 }
		argv = [ 'run.py', 'execute', tool, '--arguments', json.dumps( arguments ) ]
		envelope = { 'ok': True, 'data': { 'bill': 1 }, 'error': None, 'metadata': { } }
		with patch.object( sys, 'argv', argv ), patch.object( Registry, 'execute',
				return_value=envelope ) as execute, redirect_stdout( io.StringIO( ) ) as output:
			self.assertEqual( main( skill ), 0 )
			self.assertEqual( json.loads( output.getvalue( ) ), envelope )
			execute.assert_called_once_with( name=tool, arguments=arguments )
		with patch.object( sys, 'argv', argv ), patch.object( Registry, 'execute',
				return_value={ 'ok': False, 'data': None } ), redirect_stdout( io.StringIO( ) ):
			self.assertEqual( main( skill ), 1 )
		with patch.object( sys, 'argv', [ 'run.py', 'schema', tool ] ), patch.object(
				Registry, 'to_openai_responses', return_value=[ { 'name': tool } ] ), redirect_stdout(
				io.StringIO( ) ) as output:
			self.assertEqual( main( skill ), 0 )
			self.assertEqual( json.loads( output.getvalue( ) )[ 'name' ], tool )
		with patch.object( sys, 'argv', [ 'run.py', 'execute', tool, '--arguments', '{' ] ), patch.object(
				Logger, 'write' ), redirect_stderr( io.StringIO( ) ):
			self.assertEqual( main( skill ), 2 )
		with patch.object( sys, 'argv', [ 'run.py', 'schema', 'weather_current' ] ), redirect_stderr(
				io.StringIO( ) ), self.assertRaises( SystemExit ) as error:
			main( skill )
		self.assertEqual( error.exception.code, 2 )


if __name__ == '__main__':
	unittest.main( )
