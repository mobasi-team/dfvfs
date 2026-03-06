# -*- coding: utf-8 -*-
"""The 7z path specification resolver helper implementation."""

from dfvfs.lib import definitions
from dfvfs.resolver_helpers import manager
from dfvfs.resolver_helpers import resolver_helper


class SevenZipResolverHelper(resolver_helper.ResolverHelper):
  """7z resolver helper."""

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_SEVENZIP


manager.ResolverHelperManager.RegisterHelper(SevenZipResolverHelper())
