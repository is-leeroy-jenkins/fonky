"""Native demographic analysis skill.

Purpose:
    Provides the demographic analysis tool profile through Fonky's shared registry.

Copyright:
    Copyright © 2026 Terry Eppler.

License:
    MIT. See LICENSE.txt in the Fonky repository.
"""
from __future__ import annotations

from typing import List
from ..monky import Registry
from . import SKILL_TOOLS, create_registry as select_registry

# -------- SKILL PROFILE --------

TOOLS: tuple[ str, ... ] = SKILL_TOOLS[ 'demographic-analysis' ]

def create_registry( names: List[ str ] ) -> Registry:
	"""Create a registry for demographic analysis.

	Purpose:
		Enables only host-authorized tools from the demographic analysis profile.
		Delegates selection and validation to the shared Skittles registry factory.

	Args:
		names (List[str]): Ordered tool names; an empty list disables all tools.

	Returns:
		Registry: Independent registry for native schema export and execution.

	Raises:
		Error: If selection or registry construction fails.
	"""
	return select_registry( 'demographic-analysis', names )
