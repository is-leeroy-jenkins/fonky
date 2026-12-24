"""
    ******************************************************************************************
      Assembly:                skittles
      Filename:                __init__.py
      Author:                  Terry D. Eppler
      Created:                 12-05-2026

      Last Modified By:        Terry D. Eppler
      Last Modified On:        12-05-2026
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
        Provides the meteorological analysis tool profile through Fonky's shared registry.
    </summary>
    ******************************************************************************************
"""
from __future__ import annotations

from typing import List
from ...monky import Registry
from .. import SKILL_TOOLS, create_registry as select_registry

# -------- SKILL PROFILE --------

TOOLS: tuple[ str, ... ] = SKILL_TOOLS[ 'meteorological_analysis' ]

def create_registry( names: List[ str ] ) -> Registry:
	"""Create a registry for meteorological analysis.

	Purpose:
		Enables only host-authorized tools from the meteorological analysis profile.
		Delegates selection and validation to the shared Skittles registry factory.

	Args:
		names (List[str]): Ordered tool names; an empty list disables all tools.

	Returns:
		Registry: Independent registry for native schema export and execution.

	Raises:
		Error: If selection or registry construction fails.
	"""
	return select_registry( 'meteorological_analysis', names )
