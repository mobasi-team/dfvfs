# -*- coding: utf-8 -*-
"""The 7z path specification resolver helper implementation."""

from dfvfs.file_io import seven_zip_file_io
from dfvfs.lib import definitions
from dfvfs.resolver_helpers import manager
from dfvfs.resolver_helpers import resolver_helper
from dfvfs.vfs import seven_zip_file_system


class SevenZipResolverHelper(resolver_helper.ResolverHelper):
  """7z resolver helper."""

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_SEVENZIP

  def NewFileObject(self, resolver_context, path_spec):
    """Creates a new file input/output (IO) object."""
    return seven_zip_file_io.SevenZipFile(resolver_context, path_spec)

  def NewFileSystem(self, resolver_context, path_spec):
    """Creates a new file system object."""
    return seven_zip_file_system.SevenZipFileSystem(
        resolver_context, path_spec)


manager.ResolverHelperManager.RegisterHelper(SevenZipResolverHelper())
