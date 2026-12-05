"""Compatibility exports for the former local AI tool module.

Purpose:
    Preserves the public imports and tool identifiers used by existing Fonky
    applications. All implementations and standalone callable interfaces now
    reside in fonky.loco; this module contains no independent tool logic.
"""
from __future__ import annotations

from .loco import (
    local_calculate,
    local_percentage,
    local_file_list,
    local_file_read,
    local_file_exists,
    local_file_info,
    local_file_hash,
    local_sqlite_tables,
    local_sqlite_schema,
    local_sqlite_query,
    local_excel_sheets,
    local_excel_cell,
    local_excel_range,
    local_excel_write_range,
    local_word_read,
    local_word_create,
    local_word_append,
    local_word_replace,
    local_slides_create,
    local_slides_add_slide,
    local_slides_add_text,
    local_outlook_messages,
    local_outlook_search,
    local_outlook_read,
    local_outlook_draft,
    local_windows_list,
    local_windows_controls,
    local_system_info,
    local_disk_usage,
    local_tool_schema,
)

__all__ = [
    'local_calculate',
    'local_percentage',
    'local_file_list',
    'local_file_read',
    'local_file_exists',
    'local_file_info',
    'local_file_hash',
    'local_sqlite_tables',
    'local_sqlite_schema',
    'local_sqlite_query',
    'local_excel_sheets',
    'local_excel_cell',
    'local_excel_range',
    'local_excel_write_range',
    'local_word_read',
    'local_word_create',
    'local_word_append',
    'local_word_replace',
    'local_slides_create',
    'local_slides_add_slide',
    'local_slides_add_text',
    'local_outlook_messages',
    'local_outlook_search',
    'local_outlook_read',
    'local_outlook_draft',
    'local_windows_list',
    'local_windows_controls',
    'local_system_info',
    'local_disk_usage',
]
