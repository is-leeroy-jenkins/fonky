"""Regression coverage for Fonky's reusable Agent Skills.

Purpose:
    Verifies skill profile integrity, explicit selection, native dispatch, and
    provider mappings without making live provider requests.

Copyright (c) 2026 Terry Eppler.
Licensed under the MIT License. See LICENSE.txt in the Fonky repository.
"""
from __future__ import annotations

import ast
import datetime as dt
import inspect
import unittest
from importlib import import_module
from importlib.resources import files
from unittest.mock import patch

from fonky.boogr import Error, Logger
from fonky.models import ToolDef
from fonky.monky import Catalog, Entry, Registry, throw_if
from fonky.skittles import SKILL_TOOLS, create_registry


class SkittlesTests( unittest.TestCase ):
	"""Verify skill metadata, selection, and execution contracts.

	Attributes:
	    None: Tests create independent local fixtures.
	"""

	def test_profiles_and_resources( self ) -> None:
		"""Verify each profile matches its bundled skill and catalog entries."""
		catalog = Catalog( )
		root = files( 'fonky.skittles' )
		expected = { 'legislative_research', 'environmental_analysis',
			'meteorological_analysis', 'geospatial_research',
			'scientific_research', 'demographic_analysis' }
		self.assertEqual( set( SKILL_TOOLS ), expected )
		self.assertEqual( sum( len( names ) for names in SKILL_TOOLS.values( ) ), 46 )
		self.assertEqual( len( { name for names in SKILL_TOOLS.values( ) for name in names } ), 43 )
		for skill, names in SKILL_TOOLS.items( ):
			with self.subTest( skill=skill ):
				self.assertTrue( names )
				self.assertEqual( len( names ), len( set( names ) ) )
				module = import_module( f'fonky.skittles.{skill.replace( "-", "_" )}' )
				bundle = files( module )
				self.assertTrue( bundle.joinpath( '__init__.py' ).is_file( ) )
				self.assertTrue( root.joinpath( skill, 'SKILL.md' ).is_file( ) )
				self.assertTrue( root.joinpath( skill, 'references', 'providers.md' ).is_file( ) )
				document = bundle.joinpath( 'SKILL.md' ).read_text( encoding='utf-8' )
				self.assertTrue( document.startswith( f'---\nname: {skill}\n' ) )
				listed = [ line.split( '`' )[ 1 ] for line in document.splitlines( )
					if line.startswith( '- `' ) ]
				self.assertEqual( listed, list( names ) )
				self.assertTrue( bundle.joinpath( 'references', 'providers.md' ).is_file( ) )
				self.assertEqual( module.TOOLS, names )
				registry = module.create_registry( [ names[ 0 ] ] )
				self.assertEqual( registry.names, [ names[ 0 ] ] )
				for name in names:
					self.assertEqual( catalog.get_entry( name ).name, name )

	def test_provider_bindings( self ) -> None:
		"""Verify every bundled tool resolves to a declared fetcher method."""
		source = files( 'fonky' ).joinpath( 'fetchers.py' )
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
			first = create_registry( 'legislative_research', [ 'congress_get_bill' ] )
			second = create_registry( 'legislative_research', [ ] )
			self.assertEqual( first.names, [ 'congress_get_bill' ] )
			self.assertEqual( second.names, [ ] )
			with self.assertRaises( Error ):
				create_registry( 'unknown', [ ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative_research', [ 'weather_current' ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative_research', [ 'congress_get_bill', 'congress_get_bill' ] )
			with self.assertRaises( Error ):
				create_registry( 'legislative_research', 'congress_get_bill' )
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
		registry = create_registry( 'legislative_research', [ 'congress_get_bill' ] )
		with patch.object( Catalog, 'get_tool', return_value=tool ), patch.object( Logger, 'write' ):
			result = registry.execute( 'congress_get_bill',
				{ 'congress': 119, 'bill_type': 'hr', 'bill_number': 1 } )
			self.assertTrue( result[ 'ok' ] )
			self.assertEqual( result[ 'data' ][ 'congress' ], 119 )
			self.assertFalse( registry.execute( 'congress_get_bill', { } )[ 'ok' ] )

	def test_required_value_guard( self ) -> None:
		"""Verify the canonical guard and valid falsey scalar values."""
		self.assertEqual( list( inspect.signature( throw_if ).parameters ), [ 'name', 'value' ] )
		for value in (None, '', '  ', [ ], { }, ( ), set( )):
			with self.subTest( value=value ), self.assertRaises( ValueError ):
				throw_if( 'value', value )
		for value in (0, 0.0, False, 'value', [ 0 ]):
			self.assertIsNone( throw_if( 'value', value ) )

	def test_selection_contract( self ) -> None:
		"""Verify invalid selections preserve state and empty selections disable tools."""
		registry = create_registry( 'legislative_research', [ 'congress_get_bill' ] )
		with patch.object( Logger, 'write' ):
			for names in (None, 'congress_get_bill', [ 1 ], [ '' ],
					[ 'congress_get_bill', 'unknown' ], [ 'congress_get_bill', 'congress_get_bill' ]):
				with self.subTest( names=names ), self.assertRaises( Error ):
					registry.select( names )
				self.assertEqual( registry.names, [ 'congress_get_bill' ] )
			for names in ([ 1 ], [ '' ], None):
				with self.assertRaises( Error ):
					create_registry( 'legislative_research', names )
		registry.select( [ ] )
		self.assertEqual( registry.names, [ ] )
		self.assertEqual( registry.to_openai_responses( ), [ ] )

	def test_native_execution_contract( self ) -> None:
		"""Verify custom tools, date conversion, schemas, and execution failures."""
		def no_arguments( ) -> dict:
			"""Return a deterministic result without provider arguments."""
			return { 'value': 0, 'ok': False }

		def date_tool( day: dt.date ) -> str:
			"""Return the supplied ISO date."""
			return day.isoformat( )

		catalog = Catalog( include_defaults=False )
		catalog.register( Entry( name='no_arguments', category='test', description='No arguments',
			factory=lambda: ToolDef.from_callable( no_arguments, name='no_arguments',
				category='test', strict=False ) ) )
		catalog.register( Entry( name='date_tool', category='test', description='Date',
			factory=lambda: ToolDef.from_callable( date_tool, name='date_tool',
				category='test', strict=False ) ) )
		registry = Registry( catalog )
		registry.select( [ 'no_arguments', 'date_tool' ] )
		self.assertEqual( registry.execute( 'no_arguments', { } )[ 'data' ],
			{ 'value': 0, 'ok': False } )
		self.assertEqual( registry.execute( 'date_tool', { 'day': '2026-01-01' } )[ 'data' ],
			'2026-01-01' )
		self.assertEqual( len( registry.to_openai( ) ), 2 )
		self.assertEqual( len( registry.to_openai_responses( ) ), 2 )
		self.assertEqual( len( registry.to_grok( ) ), 2 )
		self.assertEqual( len( registry.to_gemini( ) ), 2 )
		with patch.object( Logger, 'write' ):
			for arguments in (None, [ ], { 'day': 1 }, { }, { 'unexpected': 1 }):
				self.assertFalse( registry.execute( 'date_tool', arguments )[ 'ok' ] )
			self.assertFalse( registry.execute( 'unknown', { } )[ 'ok' ] )

	def test_wrapped_error_identity( self ) -> None:
		"""Verify delegated failures preserve original diagnostics."""
		registry = Registry( )
		exception = Error( ValueError( 'Original failure' ), module='source' )
		exception.logged = True
		with patch.object( Catalog, 'get_entry', side_effect=exception ), patch.object( Logger, 'write' ) as log:
			with self.assertRaises( Error ) as error:
				registry.register( 'example' )
			self.assertIs( error.exception, exception )
			log.assert_not_called( )
		with patch.object( Registry, 'get_tool', side_effect=exception ), patch.object( Logger, 'write' ):
			result = registry.execute( 'example', { } )
			self.assertFalse( result[ 'ok' ] )
			self.assertEqual( result[ 'error' ][ 'type' ], 'ValueError' )
			self.assertEqual( exception.module, 'source' )


if __name__ == '__main__':
	unittest.main( )
