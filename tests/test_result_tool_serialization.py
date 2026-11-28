"""Regression coverage for the agent-facing HTTP response representation."""
from __future__ import annotations

import json
import unittest
from requests import Response
from unittest.mock import patch
from fonky.boogr import Error, Logger
from fonky.models import Result, ToolDef


class ResultToolSerializationTests( unittest.TestCase ):
	"""Verify serialization preserves core state and removes authentication metadata."""

	def test_tool_serialization_preserves_core_result( self ) -> None:
		"""Verify agent output is JSON-compatible and core response remains unchanged."""
		response = Response( )
		response.url = 'https://example.org/?api_key=private-value&x=1'
		response.status_code = 200
		response.encoding = 'utf-8'
		response._content = b'<html>Example: key=ordinary-text</html>'
		response.headers[ 'Content-Type' ] = 'text/html'
		response.headers[ 'Set-Cookie' ] = 'session=private-cookie'
		result = Result( response )
		output = result.to_tool_dict( )
		self.assertEqual( output[ 'text' ], '<html>Example: key=ordinary-text</html>' )
		self.assertEqual( output[ 'status_code' ], 200 )
		self.assertNotIn( 'Set-Cookie', output[ 'headers' ] )
		self.assertNotIn( 'private-value', json.dumps( output ) )
		self.assertNotIn( 'private-cookie', json.dumps( output ) )
		self.assertIn( 'private-value', result.to_dict( )[ 'url' ] )
		self.assertIn( 'Set-Cookie', response.headers )
		self.assertIs( result.response, response )


class ToolDefinitionTests( unittest.TestCase ):
	"""Verify tool argument contracts and dynamic method resolution."""

	def test_invalid_tool_arguments( self ) -> None:
		"""Reject invalid callable, strictness and execution argument values."""
		with self.assertRaises( Error ):
			ToolDef.from_callable( 1 )
		with self.assertRaises( Error ):
			ToolDef.from_callable( lambda: 1, strict=1 )
		tool = ToolDef.from_callable( lambda: 1 )
		with patch.object( Logger, 'write' ) as write:
			result = tool.call( [ ] )
			self.assertFalse( result[ 'ok' ] )
			write.assert_called_once( )
		self.assertEqual( tool.call( { } )[ 'data' ], 1 )

	def test_dynamic_method_resolution( self ) -> None:
		"""Preserve bound method dispatch and reject missing methods."""
		target = 'Fonky'
		tool = ToolDef.from_method( target, 'upper' )
		self.assertEqual( tool.call( )[ 'data' ], 'FONKY' )
		with self.assertRaises( Error ):
			ToolDef.from_method( target, 'missing_method' )
		with self.assertRaises( Error ):
			ToolDef.from_method( target, 1 )


if __name__ == '__main__':
	unittest.main( )
