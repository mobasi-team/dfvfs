# -*- coding: utf-8 -*-
"""The 7z format analyzer helper implementation."""

from dfvfs.analyzer import analyzer
from dfvfs.analyzer import analyzer_helper
from dfvfs.analyzer import specification
from dfvfs.lib import definitions


class SevenZipAnalyzerHelper(analyzer_helper.AnalyzerHelper):
  """7z analyzer helper."""

  FORMAT_CATEGORIES = frozenset([
      definitions.FORMAT_CATEGORY_ARCHIVE])

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_SEVENZIP

  def GetFormatSpecification(self):
    """Retrieves the format specification.

    Returns:
      FormatSpecification: format specification or None if the format cannot
          be defined by a specification object.
    """
    format_specification = specification.FormatSpecification(
        self.type_indicator)

    # 7z file signature.
    format_specification.AddNewSignature(b'7z\xbc\xaf\x27\x1c', offset=0)

    return format_specification


analyzer.Analyzer.RegisterHelper(SevenZipAnalyzerHelper())
