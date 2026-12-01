"""Command-line execution for the bundled Fonky Agent Skills.

Purpose:
    Resolves an explicitly selected tool through its skill profile, exports
    its function schema, or executes it with JSON arguments using Registry.

Copyright (c) 2026 Terry Eppler.
Licensed under the MIT License. See LICENSE.txt in the Fonky repository.
"""
from __future__ import annotations

import argparse
import json
import sys

from ..boogr import Error, Logger
from ..monky import throw_if
from . import SKILL_TOOLS, create_registry


def main( skill: str ) -> int:
	"""Run a skill tool command.

	Purpose:
	    Parses the command-line operation and tool selection, obtains an
	    independent registry, and prints a JSON schema or result envelope.
	    Provider credentials and permissions remain under host control.

	Args:
	    skill (str): Fixed skill name supplied by the bundle's entry point.

	Returns:
	    int: Zero for success, one for a failed tool execution, or two for
	        invalid input or initialization failure.
	"""
	try:
		throw_if( 'skill', skill, str )
		if skill not in SKILL_TOOLS:
			raise ValueError( 'Unknown skill.' )

		# -------- COMMAND-LINE ARGUMENTS --------

		parser = argparse.ArgumentParser( description=f'Fonky {skill}' )
		commands = parser.add_subparsers( dest='operation', required=True )
		schema = commands.add_parser( 'schema', help='Export a function schema.' )
		schema.add_argument( 'tool', choices=SKILL_TOOLS[ skill ] )
		execute = commands.add_parser( 'execute', help='Execute an approved tool.' )
		execute.add_argument( 'tool', choices=SKILL_TOOLS[ skill ] )
		execute.add_argument( '--arguments', default='{}', help='JSON object of named arguments.' )
		options = parser.parse_args( )

		# -------- TOOL EXECUTION --------

		registry = create_registry( skill, [ options.tool ] )
		if options.operation == 'schema':
			print( json.dumps( registry.to_openai_responses( )[ 0 ], allow_nan=False ) )
			return 0

		arguments = json.loads( options.arguments )
		result = registry.execute( name=options.tool, arguments=arguments )
		print( json.dumps( result, allow_nan=False ) )
		return 0 if result[ 'ok' ] else 1
	except Exception as e:
		exception = e if isinstance( e, Error ) else Error( e )
		exception.module = 'skittles.runner'
		exception.cause = 'main'
		exception.method = 'main( skill: str ) -> int'
		Logger( ).write( exception )
		print( json.dumps( { 'ok': False, 'data': None,
			'error': { 'message': 'Skill command failed. Check arguments and local exception log.' } } ),
			file=sys.stderr )
		return 2
