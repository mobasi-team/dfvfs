# -*- coding: utf-8 -*-
"""The TAR path specification implementation."""

from dfvfs.lib import definitions
from dfvfs.path import factory
from dfvfs.path import location_path_spec


class TARPathSpec(location_path_spec.LocationPathSpec):
  """TAR file path specification."""

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_TAR

  def __init__(
      self, location=None, parent=None, entry_index=None,
      stored_location=None, **kwargs):
    """Initializes a path specification.

    Note that the TAR file path specification must have a parent.

    Args:
      location (str): TAR file internal location string prefixed with a path
          separator character.
      parent (Optional[PathSpec]): parent path specification.

    Raises:
      ValueError: when parent is not set.
    """
    if not parent:
      raise ValueError('Missing parent value.')

    super(TARPathSpec, self).__init__(
        location=location, parent=parent, **kwargs)
    self.entry_index = entry_index
    self.stored_location = stored_location

  @property
  def comparable(self):
    """str: comparable representation of the path specification."""
    comparable_string = f'location: {self.location:s}'

    if self.stored_location is not None:
      comparable_string = ''.join([
          comparable_string, f', stored_location: {self.stored_location:s}'])

    if self.entry_index is not None:
      comparable_string = ''.join([
          comparable_string, f', entry_index: {self.entry_index:d}'])

    return self._GetComparable(sub_comparable_string=comparable_string)


factory.Factory.RegisterPathSpec(TARPathSpec)
