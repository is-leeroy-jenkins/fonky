"""Regression coverage for OpenSky authentication state and configuration."""
from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from fonky import config as cfg
from fonky.boogr import Error
from fonky.fetchers import OpenSky


class OpenSkyAuthenticationTests( unittest.TestCase ):
	"""Verify constructor credentials and authorization-state isolation."""

	def test_constructor_uses_configured_secret( self ) -> None:
		"""Verify the constructor uses the dedicated configuration constant."""
		with patch.object( cfg, 'OPENSKY_API_CLIENT_ID', 'test-client' ), patch.object( cfg, 'OPENSKY_API_CLIENT_SECRET', 'test-secret' ):
			client = OpenSky( )
		self.assertEqual( client.client_id, 'test-client' )
		self.assertEqual( client.client_secret, 'test-secret' )

	def test_anonymous_request_clears_stale_authentication( self ) -> None:
		"""Verify an anonymous operation cannot reuse an old authorization header."""
		client = OpenSky( )
		client.client_id = None
		client.client_secret = None
		client.access_token = 'old-token'
		client.headers[ 'Authorization' ] = 'Bearer old-token'
		with patch( 'fonky.fetchers.requests.post' ) as request:
			self.assertIsNone( client.authenticate( ) )
		request.assert_not_called( )
		self.assertIsNone( client.access_token )
		self.assertNotIn( 'Authorization', client.headers )

	def test_partial_credentials_are_rejected( self ) -> None:
		"""Verify incomplete credentials cannot initiate an OAuth request."""
		client = OpenSky( )
		client.client_id = 'test-client'
		client.client_secret = None
		with patch( 'fonky.fetchers.requests.post' ) as request:
			with self.assertRaises( Error ):
				client.authenticate( )
		request.assert_not_called( )

	def test_missing_token_clears_stale_authentication( self ) -> None:
		"""Verify malformed successful OAuth responses cannot reuse an old token."""
		client = OpenSky( )
		client.client_id = 'test-client'
		client.client_secret = 'test-secret'
		client.access_token = 'old-token'
		client.headers[ 'Authorization' ] = 'Bearer old-token'
		response = Mock( )
		response.json.return_value = { }
		with patch( 'fonky.fetchers.requests.post', return_value=response ):
			with self.assertRaises( Error ):
				client.authenticate( )
		self.assertIsNone( client.access_token )
		self.assertNotIn( 'Authorization', client.headers )

	def test_successful_authentication_sets_header( self ) -> None:
		"""Verify an OAuth token is returned and assigned to the request header."""
		client = OpenSky( )
		client.client_id = 'test-client'
		client.client_secret = 'test-secret'
		response = Mock( )
		response.json.return_value = { 'access_token': 'new-token' }
		with patch( 'fonky.fetchers.requests.post', return_value=response ):
			self.assertEqual( client.authenticate( ), 'new-token' )
		self.assertEqual( client.headers[ 'Authorization' ], 'Bearer new-token' )


if __name__ == '__main__':
	unittest.main( )
