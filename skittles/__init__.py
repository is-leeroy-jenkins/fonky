"""
    ******************************************************************************************
      Assembly:                skittles
      Filename:                __init__.py
      Author:                  Terry D. Eppler
      Created:                 09-05-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        09-06-2026
    ******************************************************************************************
    <copyright file="__init__.py" company="Terry D. Eppler">

         __init__.py
         Copyright © 2026 Terry D. Eppler

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”), to deal
     in the Software without restriction, including without limitation the rights
     to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
     of the Software, and to permit persons to whom the Software is furnished to do so,
     subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
     PARTICULAR PURPOSE AND NON-INFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
     HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
     CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE
     OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

     You can contact me at: terryeppler@gmail.com or eppler.terry@epa.gov

    </copyright>
    <summary>
        __init__.py
    </summary>
    ******************************************************************************************
"""
from __future__ import annotations

from types import MappingProxyType
from typing import List, Mapping
from ..boogr import Error, Logger
from ..monky import Registry, throw_if



# ---------------- SKILL TOOL PROFILES ----------------

SKILL_TOOLS: Mapping[ str, tuple[ str, ... ] ] = MappingProxyType( {
	'legislative-research': (
		'congress_list_sessions',
		'congress_list_bills',
		'congress_get_bill',
		'congress_list_laws',
		'congress_get_law',
		'congress_list_reports',
		'congress_get_report',
		'govinfo_search',
		'govinfo_get_package',
		'govinfo_list_collection',
	),
	'environmental-analysis': (
		'nasa_get_natural_events',
		'nasa_get_event_categories',
		'nasa_get_fire_hotspots',
		'airnow_current_air_quality',
		'airnow_current_coordinates',
		'epa_get_environmental_data',
		'epa_get_uv_index',
		'openaq_list_countries',
		'openaq_get_latest',
		'usgs_get_monitoring_locations',
		'usgs_get_latest_daily_water',
		'usgs_get_latest_continuous_water',
		'weather_historical',
	),
	'meteorological-analysis': (
		'weather_current',
		'weather_hourly_forecast',
		'weather_daily_forecast',
		'weather_historical',
		'google_weather_current',
		'google_weather_alerts',
	),
	'geospatial-research': (
		'geocode_location',
		'geocode_reverse',
		'geocode_place',
		'usgs_search_earthquakes',
		'usgs_get_monitoring_locations',
		'noaa_get_station',
	),
	'scientific-research': (
		'arxiv_search',
		'wikipedia_search',
		'nasa_get_dataset',
		'nasa_get_fireballs',
		'nasa_get_close_approaches',
		'usgs_search_earthquakes',
		'usgs_get_earthquake_feed',
	),
	'demographic-analysis': (
		'census_get_variables',
		'census_get_data',
		'un_list_datasets',
		'worldpop_list_catalog',
	),
} )


def create_registry( skill: str, names: List[ str ] ) -> Registry:
	"""Create an independent registry for a skill.

	Purpose:
		Restricts the requested operations to the selected skill profile and
		enables only the explicitly supplied names. The trusted host remains
		responsible for authorizing the selection and network access.

	Args:
		skill (str): Nonempty, exact bundled skill directory name.
		names (List[str]): Ordered, unique, nonempty strings naming host-authorized
			tools within the selected profile. An empty list disables all tools.

	Returns:
		Registry: Independent registry containing the requested tools.

	Raises:
		Error: If the skill identifier, collection type, or individual tool name
			is invalid, a tool is unauthorized or duplicated, or registry
			initialization fails.
	"""
	try:
		if not isinstance( skill, str ):
			raise TypeError( 'Argument "skill" must be str.' )
		throw_if( 'skill', skill )
		if not isinstance( names, list ):
			raise TypeError( 'Argument "names" must be list.' )
		if skill not in SKILL_TOOLS:
			raise ValueError( 'Unknown skill.' )
		for name in names:
			if not isinstance( name, str ):
				raise TypeError( 'Argument "name" must be str.' )
			throw_if( 'name', name )
			if name not in SKILL_TOOLS[ skill ]:
				raise PermissionError( 'Tool is outside the skill profile.' )

		# -------- REGISTRY CONSTRUCTION --------

		registry = Registry( )
		registry.select( names )
		return registry
	except Error:
		raise
	except Exception as e:
		exception = Error( e )
		exception.module = 'fonky.skittles'
		exception.cause = 'create_registry'
		exception.method = 'create_registry( skill: str, names: List[ str ] ) -> Registry'
		Logger( ).write( exception )
		raise exception from None
