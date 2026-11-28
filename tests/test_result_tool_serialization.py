"""Regression coverage for the agent-facing HTTP response representation."""
from __future__ import annotations

import json
import unittest
from requests import Response
from fonky.models import Result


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


if __name__ == '__main__':
	unittest.main( )
