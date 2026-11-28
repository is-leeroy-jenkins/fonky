"""Regression coverage for the file-wide redundant-validation cleanup.

Purpose:
    Verify that PurpleAir uses throw_if for caller arguments, constructor
    credentials flow to requests without repeated validators, and the
    affected environmental-data classes retain their existing behavior.
"""
from __future__ import annotations

import importlib
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


PACKAGE_PATH = Path( __file__ ).resolve( ).parents[ 1 ]
PACKAGE_SPEC = importlib.util.spec_from_file_location(
    'fonky', PACKAGE_PATH / '__init__.py',
    submodule_search_locations=[ str( PACKAGE_PATH ) ] )
package = importlib.util.module_from_spec( PACKAGE_SPEC )
sys.modules[ 'fonky' ] = package
PACKAGE_SPEC.loader.exec_module( package )
fetchers = importlib.import_module( 'fonky.fetchers' )
Error = importlib.import_module( 'fonky.boogr' ).Error


class PurpleAirValidationTests( unittest.TestCase ):
    """Cover the entire PurpleAir request and dispatch flow."""

    def setUp( self ) -> None:
        """Prepare a configured, isolated sensor client."""
        self.air = fetchers.PurpleAir( )
        self.air.api_key = 'test-key'
        self.air.headers[ 'X-API-Key' ] = self.air.api_key

    def test_list_sensors_and_shape_rows( self ) -> None:
        """Preserve bounding-box request fields and normalized sensor rows."""
        response = Mock( )
        response.url = 'https://api.purpleair.com/v1/sensors'
        response.json.return_value = { 'fields': ['sensor_index', 'name', 'pm2.5'],
            'data': [[123, 'Sensor One', 7.5]] }

        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            result = self.air.fetch_sensors( nwlng=-78, nwlat=39,
                selng=-77, selat=38, location_type=0, max_age=0 )

        self.assertEqual( result[ 'mode' ], 'sensors' )
        self.assertEqual( result[ 'rows' ][0]['Sensor Index'], 123 )
        self.assertEqual( result[ 'rows' ][0]['PM2.5'], 7.5 )
        self.assertEqual( request.call_args.kwargs['headers']['X-API-Key'], 'test-key' )
        self.assertEqual( request.call_args.kwargs['params']['nwlng'], -78.0 )

    def test_single_sensor_and_public_dispatch( self ) -> None:
        """Keep the single-sensor response schema and mode routing."""
        response = Mock( )
        response.url = 'https://api.purpleair.com/v1/sensors/123'
        response.json.return_value = { 'sensor': {
            'sensor_index': 123, 'name': 'Sensor One', 'model': 'PA-II' } }
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            result = self.air.fetch( mode='sensor', sensor_index=123 )

        self.assertEqual( result['rows'][0]['Sensor Index'], 123 )
        self.assertEqual( result['rows'][0]['Model'], 'PA-II' )
        self.assertTrue( request.call_args.kwargs['url'].endswith('/sensors/123') )

    def test_missing_and_invalid_user_arguments_do_not_request( self ) -> None:
        """Reject absent inputs and invalid geographic or sensor constraints."""
        invalid = [
            lambda: self.air.fetch_sensor( sensor_index=None ),
            lambda: self.air.fetch_sensor( sensor_index=0 ),
            lambda: self.air.fetch_sensors( nwlng=None, nwlat=39, selng=-77, selat=38 ),
            lambda: self.air.fetch_sensors( nwlng=-78, nwlat=39,
                selng=-77, selat=38, location_type=2 ),
            lambda: self.air.fetch_sensors( nwlng=-77, nwlat=39,
                selng=-78, selat=38 ),
            lambda: self.air.fetch_sensors( nwlng=-78, nwlat=38,
                selng=-77, selat=39 ),
            lambda: self.air.fetch_sensors( nwlng=-78, nwlat=39,
                selng=-77, selat=38, max_age=-1 ),
            lambda: self.air.request( endpoint='invalid' ),
            lambda: self.air.request( endpoint='sensors', time=0 ),
            lambda: self.air.fetch( mode='not-supported' ),
        ]
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for operation in invalid:
                with self.subTest( operation=operation ):
                    with self.assertRaises( Error ):
                        operation( )
            request.assert_not_called( )

    def test_result_packaging_and_schema( self ) -> None:
        """Retain summary, raw payload and existing tool schema output."""
        self.air.mode = 'sensor'
        self.air.url = 'https://api.purpleair.com/v1/sensors/123'
        self.air.payload = { 'sensor': { 'sensor_index': 123 } }
        result = self.air.package_response(
            rows=[{ 'Sensor Index': 123, 'PM2.5': 9.1 }], params={ 'sensor_index': 123 } )
        self.assertEqual( result['summary']['max_pm25'], 9.1 )
        self.assertIs( result['raw'], self.air.payload )
        schema = self.air.create_schema( function='fetch', tool='PurpleAir',
            description='Air quality', parameters={'mode': {'type': 'string'}},
            required=['mode'] )
        self.assertEqual( schema['name'], 'fetch' )
        self.assertNotIn( 'validate_api_key', dir( self.air ) )
        self.assertNotIn( 'validate_bbox', dir( self.air ) )


class CredentialReuseTests( unittest.TestCase ):
    """Verify constructor-supplied key headers and URLs survive cleanup."""

    def test_openaq_uses_constructor_header( self ) -> None:
        """Use the configured header without invoking an extra key validator."""
        aq = fetchers.OpenAQ( )
        aq.api_key = 'test-key'
        aq.headers['X-API-Key'] = aq.api_key
        response = Mock( )
        response.url = 'https://api.openaq.org/v3/locations'
        response.json.return_value = { 'meta': {}, 'results': [] }

        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            aq.request( endpoint='locations', params={ 'limit': 1 } )

        self.assertEqual( request.call_args.kwargs['headers']['X-API-Key'], 'test-key' )
        self.assertNotIn( 'validate_api_key', dir( aq ) )

    def test_firms_uses_initialized_map_key( self ) -> None:
        """Build FIRMS API paths from stored configuration without revalidating it."""
        firms = fetchers.Firms( )
        firms.map_key = 'test-map-key'
        with patch.object( firms, 'request_csv', return_value={ 'ok': True } ):
            with patch.object( firms, 'csv_to_rows', return_value=[] ):
                firms.fetch_data_availability( sensor='ALL' )

        self.assertIn( '/test-map-key/ALL', firms.url )
        self.assertNotIn( 'validate_map_key', dir( firms ) )


class CongressValidationTests( unittest.TestCase ):
    """Cover canonical legislative identifiers at public request boundaries."""

    def setUp( self ) -> None:
        """Prepare an isolated Congress client with configured credentials."""
        self.congress = fetchers.Congress( )
        self.congress.api_key = 'test-key'

    def test_canonical_identifiers_and_optional_filters( self ) -> None:
        """Preserve list and detail endpoint paths and unfiltered list requests."""
        response = Mock( )
        response.json.return_value = { }
        cases = [
            ( lambda: self.congress.fetch_bills( 119, 'hr' ), '/bill/119/hr' ),
            ( lambda: self.congress.fetch_bill( 119, 'hr', 1 ), '/bill/119/hr/1' ),
            ( lambda: self.congress.fetch_laws( 119, 'pub' ), '/law/119/pub' ),
            ( lambda: self.congress.fetch_law( 119, 'pub', 1 ), '/law/119/pub/1' ),
            ( lambda: self.congress.fetch_reports( 119, 'hrpt' ),
                '/committee-report/119/hrpt' ),
            ( lambda: self.congress.fetch_report( 119, 'hrpt', 1 ),
                '/committee-report/119/hrpt/1' ),
            ( lambda: self.congress.fetch_bills( 119 ), '/bill/119' ),
            ( lambda: self.congress.fetch_laws( 119 ), '/law/119' ),
            ( lambda: self.congress.fetch_reports( 119 ), '/committee-report/119' ),
        ]
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            for operation, suffix in cases:
                with self.subTest( suffix=suffix ):
                    result = operation( )
                    self.assertEqual( request.call_args.kwargs['url'],
                        self.congress.base_url + suffix )
                    self.assertEqual( result['url'], self.congress.base_url + suffix )
                    self.assertEqual( request.call_args.kwargs['params']['api_key'],
                        'test-key' )

    def test_noncanonical_and_missing_identifiers( self ) -> None:
        """Reject invalid selectors without issuing provider requests."""
        cases = [
            lambda: self.congress.fetch_bills( 119, 'HR' ),
            lambda: self.congress.fetch_bill( 119, ' hr ', 1 ),
            lambda: self.congress.fetch_bill( 119, '', 1 ),
            lambda: self.congress.fetch_laws( 119, 'PUB' ),
            lambda: self.congress.fetch_law( 119, ' pub ', 1 ),
            lambda: self.congress.fetch_law( 119, '', 1 ),
            lambda: self.congress.fetch_reports( 119, 'HRPT' ),
            lambda: self.congress.fetch_report( 119, ' hrpt ', 1 ),
            lambda: self.congress.fetch_report( 119, '', 1 ),
        ]
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for operation in cases:
                with self.subTest( operation=operation ):
                    with self.assertRaises( Error ):
                        operation( )
            request.assert_not_called( )

    def test_removed_normalizers( self ) -> None:
        """Verify the redundant identifier helpers are absent."""
        for name in ( 'normalize_bill_type', 'normalize_law_type',
                'normalize_report_type' ):
            self.assertNotIn( name, dir( self.congress ) )
            self.assertNotIn( name, vars( fetchers.Congress ) )


class USGSValidationTests( unittest.TestCase ):
    """Cover the four USGS request boundaries and preserved query parameters."""

    def test_earthquake_feed( self ) -> None:
        """Preserve a canonical feed and reject malformed selectors."""
        earthquakes = fetchers.USGSEarthquakes( )
        response = Mock( )
        response.json.return_value = { 'features': [ ], 'metadata': { } }
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            earthquakes.fetch_feed( feed='all_day.geojson' )
            self.assertEqual( request.call_args.kwargs['url'],
                earthquakes.feed_url + '/all_day.geojson' )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for feed in ( '', ' all_day.geojson ', '../all_day.geojson' ):
                with self.subTest( feed=feed ):
                    with self.assertRaises( Error ):
                        earthquakes.fetch_feed( feed=feed )
            request.assert_not_called( )
        self.assertNotIn( 'validate_feed', vars( fetchers.USGSEarthquakes ) )

    def test_water_collection_and_query_parameters( self ) -> None:
        """Preserve filters and constructor-owned credentials for every collection."""
        water = fetchers.USGSWaterData( )
        water.api_key = 'test-key'
        response = Mock( )
        response.json.return_value = { 'features': [ ] }
        for collection in ( 'monitoring-locations', 'time-series-metadata',
                'latest-continuous', 'latest-daily' ):
            with self.subTest( collection=collection ):
                with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
                    water.request( collection=collection,
                        params={ 'limit': 7, 'offset': 0, 'unused': '', 'missing': None } )
                self.assertEqual( request.call_args.kwargs['url'],
                    water.base_url + '/' + collection + '/items' )
                self.assertEqual( request.call_args.kwargs['params'],
                    { 'limit': 7, 'offset': 0 } )
                self.assertEqual( request.call_args.kwargs['headers']['X-API-Key'],
                    'test-key' )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for collection in ( '', ' monitoring-locations ', 'invalid' ):
                with self.subTest( collection=collection ):
                    with self.assertRaises( Error ):
                        water.request( collection=collection, params={ 'limit': 7 } )
            request.assert_not_called( )
        self.assertNotIn( 'validate_collection', vars( fetchers.USGSWaterData ) )

    def test_national_map_endpoint_and_query_parameters( self ) -> None:
        """Preserve product filters and allow a parameterless dataset request."""
        national_map = fetchers.USGSTheNationalMap( )
        response = Mock( )
        response.json.return_value = { 'items': [ ] }
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            national_map.request( endpoint='datasets', params={ } )
            self.assertEqual( request.call_args.kwargs['params'], { } )
            self.assertEqual( request.call_args.kwargs['url'],
                national_map.base_url + '/datasets' )
            national_map.request( endpoint='products',
                params={ 'q': 'elevation', 'max': 7, 'offset': 0, 'bbox': '' } )
            self.assertEqual( request.call_args.kwargs['params'],
                { 'q': 'elevation', 'max': 7, 'offset': 0 } )
            self.assertEqual( request.call_args.kwargs['url'],
                national_map.base_url + '/products' )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for endpoint in ( '', 'PRODUCTS', ' products ', '../products' ):
                with self.subTest( endpoint=endpoint ):
                    with self.assertRaises( Error ):
                        national_map.request( endpoint=endpoint, params={ } )
            request.assert_not_called( )
        self.assertNotIn( 'validate_endpoint', vars( fetchers.USGSTheNationalMap ) )

    def test_sciencebase_endpoint_paths( self ) -> None:
        """Preserve canonical item paths and reject malformed or unsafe paths."""
        sciencebase = fetchers.USGSScienceBase( )
        response = Mock( )
        response.json.return_value = { 'items': [ ] }
        for endpoint in ( 'items', 'item/507f1f77bcf86cd799439011' ):
            with self.subTest( endpoint=endpoint ):
                with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
                    sciencebase.request( endpoint=endpoint, params={ 'q': 'water' } )
                self.assertEqual( request.call_args.kwargs['url'],
                    sciencebase.base_url + '/' + endpoint )
                self.assertEqual( request.call_args.kwargs['params'],
                    { 'format': 'json', 'q': 'water' } )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for endpoint in ( '', '/items', ' items ', 'item/../items',
                    'item/', 'https://example.com/items' ):
                with self.subTest( endpoint=endpoint ):
                    with self.assertRaises( Error ):
                        sciencebase.request( endpoint=endpoint )
            request.assert_not_called( )
        self.assertNotIn( 'validate_endpoint', vars( fetchers.USGSScienceBase ) )


class EnvironmentalAviationValidationTests( unittest.TestCase ):
    """Cover canonical selectors in the second four-provider cleanup batch."""

    def test_eonet_endpoints( self ) -> None:
        """Preserve supported EONET paths and reject noncanonical endpoints."""
        client = fetchers.EoNet( )
        response = Mock( )
        response.json.return_value = { }
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            for endpoint in ( 'events', 'categories' ):
                client.request( endpoint=endpoint )
                self.assertEqual( request.call_args.kwargs['url'],
                    client.base_url + '/' + endpoint )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for endpoint in ( '', 'EVENTS', ' events ', '../events' ):
                with self.assertRaises( Error ):
                    client.request( endpoint=endpoint )
            request.assert_not_called( )
        self.assertNotIn( 'validate_endpoint', vars( fetchers.EoNet ) )

    def test_openaq_endpoints( self ) -> None:
        """Preserve resource paths and reject malformed endpoint selectors."""
        client = fetchers.OpenAQ( )
        client.api_key = 'test-key'
        client.headers['X-API-Key'] = client.api_key
        response = Mock( )
        response.json.return_value = { 'meta': { }, 'results': [ ] }
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            for endpoint in ( 'countries', 'providers', 'parameters', 'locations',
                    'parameters/2/latest', 'locations/1/latest' ):
                client.request( endpoint=endpoint, params={ 'limit': 1 } )
                self.assertEqual( request.call_args.kwargs['url'],
                    client.base_url + '/' + endpoint )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for endpoint in ( '', '/locations', ' locations ', '../locations',
                    'locations/x/latest', 'https://example.com/locations' ):
                with self.assertRaises( Error ):
                    client.request( endpoint=endpoint )
            request.assert_not_called( )
        self.assertNotIn( 'validate_endpoint', vars( fetchers.OpenAQ ) )

    def test_firms_selectors( self ) -> None:
        """Preserve FIRMS selectors without repairing invalid casing."""
        client = fetchers.Firms( )
        client.map_key = 'test-key'
        with patch.object( client, 'request_csv' ) as request:
            with patch.object( client, 'csv_to_rows', return_value=[ ] ):
                client.fetch_area( source='VIIRS_SNPP_NRT' )
                self.assertIn( '/test-key/VIIRS_SNPP_NRT/world/', client.url )
                client.fetch_data_availability( sensor='ALL' )
                self.assertTrue( client.url.endswith( '/test-key/ALL' ) )
            self.assertEqual( request.call_count, 2 )
        with patch.object( client, 'request_csv' ) as request:
            for source in ( '', 'viirs_snpp_nrt', ' VIIRS_SNPP_NRT ' ):
                with self.assertRaises( Error ):
                    client.fetch_area( source=source )
            for sensor in ( '', 'all', ' ALL ' ):
                with self.assertRaises( Error ):
                    client.fetch_data_availability( sensor=sensor )
            request.assert_not_called( )
        for name in ( 'validate_source', 'validate_sensor' ):
            self.assertNotIn( name, vars( fetchers.Firms ) )

    def test_opensky_selectors( self ) -> None:
        """Preserve canonical aviation identifiers and reject malformed selectors."""
        client = fetchers.OpenSky( )
        with patch.object( client, 'request', return_value=[ ] ) as request:
            client.fetch_flights_aircraft( 'abc123', 1, 2 )
            self.assertEqual( request.call_args.kwargs['params']['icao24'], 'abc123' )
            client.fetch_arrivals_airport( 'KIAD', 1, 2 )
            self.assertEqual( request.call_args.kwargs['params']['airport'], 'KIAD' )
            client.fetch_departures_airport( 'KIAD', 1, 2 )
            self.assertEqual( request.call_args.kwargs['params']['airport'], 'KIAD' )
        with patch.object( client, 'request' ) as request:
            for identifier in ( '', 'ABC123', ' abc123 ', 'xyz123' ):
                with self.assertRaises( Error ):
                    client.fetch_flights_aircraft( identifier, 1, 2 )
            for airport in ( '', 'kiad', ' KIAD ', 'IAD' ):
                with self.assertRaises( Error ):
                    client.fetch_arrivals_airport( airport, 1, 2 )
            request.assert_not_called( )
        with patch.object( client, 'authenticate' ) as authenticate:
            for endpoint in ( '', ' /states/all ', '/unknown', '../states/all' ):
                with self.assertRaises( Error ):
                    client.request( endpoint=endpoint )
            authenticate.assert_not_called( )
        for name in ( 'validate_endpoint', 'validate_icao24', 'validate_airport' ):
            self.assertNotIn( name, vars( fetchers.OpenSky ) )


class CoordinateTemporalValidationTests( unittest.TestCase ):
    """Verify coordinate and temporal constraints at public request boundaries."""

    def test_national_map_bbox( self ) -> None:
        """Preserve valid geographic bounds and reject invalid coordinate strings."""
        client = fetchers.USGSTheNationalMap( )
        response = Mock( )
        response.json.return_value = { 'items': [ ] }
        bbox = '-180,-90,180,90'
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            client.fetch_products( bbox=bbox )
            self.assertEqual( request.call_args.kwargs['params']['bbox'], bbox )
            client.fetch_products( )
            self.assertNotIn( 'bbox', request.call_args.kwargs['params'] )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for bbox in ( None, ' ', '1,2,3', '-181,-90,180,90',
                    '0,0,0,1', '0,0,1,91', 'nan,0,1,2', '0,0,inf,2' ):
                with self.subTest( bbox=bbox ):
                    with self.assertRaises( Error ):
                        client.fetch_products( bbox=bbox )
            request.assert_not_called( )
        self.assertNotIn( 'validate_bbox', vars( fetchers.USGSTheNationalMap ) )

    def test_eonet_bounds_and_dates( self ) -> None:
        """Preserve EONET coordinate order and validate actual calendar dates."""
        client = fetchers.EoNet( )
        response = Mock( )
        response.json.return_value = { 'events': [ ] }
        bbox = '-180,90,180,-90'
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            client.fetch_events( bbox=bbox, start_date='2024-02-29',
                end_date='2024-03-01' )
            params = request.call_args.kwargs['params']
            self.assertEqual( params['bbox'], bbox )
            self.assertEqual( params['start'], '2024-02-29' )
            self.assertEqual( params['end'], '2024-03-01' )
            client.fetch_events( )
            self.assertNotIn( 'bbox', request.call_args.kwargs['params'] )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for bbox in ( None, ' ', '-180,91,180,-90', '0,0,1,1',
                    'nan,90,180,-90' ):
                with self.assertRaises( Error ):
                    client.fetch_events( bbox=bbox )
            for start, end in ( ('2024-01-01', ''), ('2023-02-29', '2023-03-01'),
                    ('2024-03-02', '2024-03-01'), (' 2024-01-01', '2024-02-01'),
                    ('20240101', '2024-02-01') ):
                with self.assertRaises( Error ):
                    client.fetch_events( start_date=start, end_date=end )
            request.assert_not_called( )
        for name in ( 'validate_bbox', 'validate_date_pair' ):
            self.assertNotIn( name, vars( fetchers.EoNet ) )

    def test_firms_area_coordinates( self ) -> None:
        """Preserve FIRMS area representation without rounding precision."""
        client = fetchers.Firms( )
        client.map_key = 'test-key'
        bbox = '-77.123456789,38.123456789,-76.123456789,39.123456789'
        with patch.object( client, 'request_csv' ) as request:
            with patch.object( client, 'csv_to_rows', return_value=[ ] ):
                client.fetch_area( 'VIIRS_SNPP_NRT', area_coordinates=bbox )
                self.assertIn( '/' + bbox + '/', client.url )
                self.assertEqual( client.area_coordinates, bbox )
                client.fetch_area( 'VIIRS_SNPP_NRT' )
                self.assertIn( '/world/', client.url )
            self.assertEqual( request.call_count, 2 )
        with patch.object( client, 'request_csv' ) as request:
            for bbox in ( '', None, 'WORLD', ' world ', '0,0,1', '0,0,0,1',
                    '-181,0,1,2', '0,-91,1,2', '0,0,1,inf', 'nan,0,1,2' ):
                with self.assertRaises( Error ):
                    client.fetch_area( 'VIIRS_SNPP_NRT', area_coordinates=bbox )
            request.assert_not_called( )
        self.assertNotIn( 'validate_area_coordinates', vars( fetchers.Firms ) )

    def test_opensky_coordinates_and_epochs( self ) -> None:
        """Reject lossy coercion and preserve integer timestamps and numeric bounds."""
        client = fetchers.OpenSky( )
        with patch.object( client, 'request', return_value={ 'states': [ ], 'time': 0 } ) as request:
            client.fetch_states( time_value=0, lamin=-90, lomin=-180,
                lamax=90, lomax=180 )
            params = request.call_args.kwargs['params']
            self.assertEqual( params, { 'time': 0, 'lamin': -90, 'lomin': -180,
                'lamax': 90, 'lomax': 180 } )
            self.assertIs( type( params['lamin'] ), int )
        with patch.object( client, 'request', return_value=[ ] ) as request:
            client.fetch_flights_aircraft( 'abc123', 0, 1 )
            self.assertEqual( request.call_args.kwargs['params']['begin'], 0 )
        with patch.object( client, 'request' ) as request:
            for value in ( -1, True, '1', 1.5 ):
                with self.assertRaises( Error ):
                    client.fetch_states( time_value=value )
                with self.assertRaises( Error ):
                    client.fetch_track_aircraft( 'abc123', time_value=value )
                with self.assertRaises( Error ):
                    client.fetch_flights_aircraft( 'abc123', value, 2 )
                with self.assertRaises( Error ):
                    client.fetch_arrivals_airport( 'KIAD', 0, value )
                with self.assertRaises( Error ):
                    client.fetch_departures_airport( 'KIAD', 0, value )
            for bounds in ( (None, 0, 1, 2), ('0', 0, 1, 2),
                    (False, 0, 1, 2), (float( 'nan' ), 0, 1, 2),
                    (-91, 0, 1, 2), (0, -181, 1, 2), (1, 0, 1, 2) ):
                with self.assertRaises( Error ):
                    client.fetch_states( lamin=bounds[0], lomin=bounds[1],
                        lamax=bounds[2], lomax=bounds[3] )
            with self.assertRaises( Error ):
                client.fetch_flights_aircraft( 'abc123', 2, 1 )
            request.assert_not_called( )
        for name in ( 'validate_epoch', 'validate_time_range', 'validate_latitude',
                'validate_longitude', 'validate_bbox' ):
            self.assertNotIn( name, vars( fetchers.OpenSky ) )


class IdentifierValidationTests( unittest.TestCase ):
    """Verify canonical identifiers and calendar dates across Batch 4 providers."""

    def test_socrata_identifiers( self ) -> None:
        """Preserve valid portal and dataset identifiers without normalization."""
        client = fetchers.Socrata( )
        response = Mock( )
        response.json.return_value = [ ]
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            client.fetch_rows( domain='data.cdc.gov', dataset_id='abcd-1234' )
            self.assertEqual( request.call_args.kwargs['url'],
                client.base_url.format( domain='data.cdc.gov', dataset='abcd-1234' ) )
            client.fetch_metadata( domain='data.cdc.gov', dataset_id='abcd-1234' )
            self.assertEqual( request.call_args.kwargs['url'],
                client.metadata_url.format( domain='data.cdc.gov', dataset='abcd-1234' ) )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for domain in ( '', 'https://data.cdc.gov', 'data.cdc.gov/path',
                    'user@data.cdc.gov', ' data.cdc.gov ', 'localhost' ):
                with self.assertRaises( Error ):
                    client.fetch_rows( domain=domain, dataset_id='abcd-1234' )
            for dataset_id in ( '', 'abcd-1234.json', '../abcd-1234',
                    'ABCD-1234', ' abcd-1234 ' ):
                with self.assertRaises( Error ):
                    client.fetch_metadata( domain='data.cdc.gov', dataset_id=dataset_id )
            request.assert_not_called( )
        for name in ( 'normalize_domain', 'normalize_dataset_id' ):
            self.assertNotIn( name, vars( fetchers.Socrata ) )

    def test_envirofacts_selectors( self ) -> None:
        """Preserve supported table paths and optional state filters."""
        client = fetchers.EnviroFacts( )
        for table, column in ( ('TRI_FACILITY', 'ST'), ('TRI_RELEASE', 'ST'),
                ('EF_W_EMISSIONS_SOURCE_GHG', 'STATE') ):
            with self.subTest( table=table ):
                self.assertEqual( client.resolve_table_path( table_name=table,
                    state_code='VA', limit=5 ), f'{table}/{column}/VA/ROWS/5/JSON' )
                self.assertEqual( client.resolve_table_path( table_name=table,
                    limit=5 ), f'{table}/ROWS/5/JSON' )
        for table in ( '', 'tri_facility', ' TRI_FACILITY ', '../TRI_FACILITY' ):
            with self.assertRaises( Error ):
                client.resolve_table_path( table_name=table )
        for state in ( 'va', ' VA ', 'VAA', None ):
            with self.assertRaises( Error ):
                client.resolve_table_path( table_name='TRI_FACILITY', state_code=state )
        for name in ( 'validate_table_name', 'validate_state_code' ):
            self.assertNotIn( name, vars( fetchers.EnviroFacts ) )

    def test_tides_station_and_dates( self ) -> None:
        """Preserve canonical station identifiers and reject invalid dates."""
        client = fetchers.TidesAndCurrents( )
        response = Mock( )
        response.json.return_value = { }
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            client.fetch_station( station_id='8638610' )
            self.assertTrue( request.call_args.kwargs['url'].endswith(
                '/stations/8638610.json' ) )
            for method in ( client.fetch_water_level, client.fetch_tide_predictions ):
                method( station_id='8638610', begin_date='20240229', end_date='20240301' )
                params = request.call_args.kwargs['params']
                self.assertEqual( params['station'], '8638610' )
                self.assertEqual( params['begin_date'], '20240229' )
                self.assertEqual( params['end_date'], '20240301' )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for station in ( '', ' 8638610 ', '../8638610', '12' ):
                with self.assertRaises( Error ):
                    client.fetch_station( station_id=station )
            for method in ( client.fetch_water_level, client.fetch_tide_predictions ):
                for begin, end in ( ('20230229', '20230301'), ('20240302', '20240301'),
                        ('2024-02-29', '20240301'), (' 20240229', '20240301') ):
                    with self.assertRaises( Error ):
                        method( station_id='8638610', begin_date=begin, end_date=end )
            request.assert_not_called( )
        for name in ( 'validate_station_id', 'validate_date_range' ):
            self.assertNotIn( name, vars( fetchers.TidesAndCurrents ) )

    def test_uv_identifiers( self ) -> None:
        """Preserve leading ZIP zeros and encode city names without path traversal."""
        client = fetchers.UvIndex( )
        response = Mock( )
        response.json.return_value = [ ]
        with patch( 'fonky.fetchers.requests.get', return_value=response ) as request:
            for method in ( client.fetch_daily_zip, client.fetch_hourly_zip ):
                method( zip_code='02108' )
                self.assertIn( '/ZIP/02108/JSON', request.call_args.kwargs['url'] )
            for method in ( client.fetch_daily_city_state, client.fetch_hourly_city_state ):
                method( city='New York', state='NY' )
                self.assertIn( '/CITY/New%20York/STATE/NY/JSON',
                    request.call_args.kwargs['url'] )
        with patch( 'fonky.fetchers.requests.get' ) as request:
            for method in ( client.fetch_daily_zip, client.fetch_hourly_zip ):
                for zip_code in ( '', ' 02108 ', '2108', 2108 ):
                    with self.assertRaises( Error ):
                        method( zip_code=zip_code )
            for method in ( client.fetch_daily_city_state, client.fetch_hourly_city_state ):
                for city, state in ( ('../Boston', 'MA'), ('..', 'MA'),
                        (' Boston ', 'MA'), ('Boston', 'ma'), ('Boston', ' MA ') ):
                    with self.assertRaises( Error ):
                        method( city=city, state=state )
            request.assert_not_called( )
        for name in ( 'validate_zip_code', 'validate_city', 'validate_state' ):
            self.assertNotIn( name, vars( fetchers.UvIndex ) )


if __name__ == '__main__':
    unittest.main( )
