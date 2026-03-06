# -*- coding: utf-8 -*-
"""The TAR file system implementation."""

import os
import tarfile

from dfvfs.lib import definitions
from dfvfs.lib import errors
from dfvfs.path import tar_path_spec
from dfvfs.resolver import resolver
from dfvfs.vfs import file_system
from dfvfs.vfs import tar_file_entry


class TARFileSystem(file_system.FileSystem):
  """Class that implements a file system using tarfile.

  Attributes:
    encoding (str): file entry name encoding.
  """

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_TAR

  def __init__(self, resolver_context, path_spec, encoding='utf-8'):
    """Initializes a file system.

    Args:
      resolver_context (Context): resolver context.
      path_spec (PathSpec): a path specification.
      encoding (Optional[str]): file entry name encoding.
    """
    super(TARFileSystem, self).__init__(resolver_context, path_spec)
    self._file_object = None
    self._tar_info_indices_by_projected_location = {}
    self._tar_info_indices_by_stored_location = {}
    self._tar_infos = []
    self._tar_file = None
    self.encoding = encoding

  def _Close(self):
    """Closes the file system.

    Raises:
      IOError: if the close failed.
    """
    self._tar_file.close()
    self._tar_file = None
    self._tar_infos = []
    self._tar_info_indices_by_projected_location = {}
    self._tar_info_indices_by_stored_location = {}
    self._file_object = None

  def _CreatePathSpecForTARInfo(self, parent_path_spec, tar_info_index):
    """Creates a path specification for a TAR info index."""
    tar_info = self._tar_infos[tar_info_index]
    stored_location = getattr(tar_info, 'name', None)
    location = self._GetProjectedLocation(stored_location)

    return tar_path_spec.TARPathSpec(
        location=location, parent=parent_path_spec, entry_index=tar_info_index,
        stored_location=stored_location)

  def _GetProjectedLocation(self, stored_location):
    """Retrieves the projected location for a stored TAR location."""
    if not stored_location:
      return self.LOCATION_ROOT

    return self.JoinPath([stored_location.rstrip(self.PATH_SEPARATOR)])

  def _GetTARInfoIndicesByPathSpec(self, path_spec):
    """Retrieves TAR info indices for a path specification."""
    entry_index = getattr(path_spec, 'entry_index', None)
    stored_location = getattr(path_spec, 'stored_location', None)
    location = getattr(path_spec, 'location', None)

    if entry_index is not None:
      if entry_index < 0 or entry_index >= len(self._tar_infos):
        return []

      if stored_location is not None:
        tar_info = self._tar_infos[entry_index]
        if getattr(tar_info, 'name', None) != stored_location:
          return []

      return [entry_index]

    if stored_location is not None:
      return list(
          self._tar_info_indices_by_stored_location.get(stored_location, []))

    if location is None:
      return []

    return list(
        self._tar_info_indices_by_projected_location.get(location, []))

  def _HasDescendantByLocation(self, location):
    """Determines if a projected location has descendants."""
    for projected_location in self._tar_info_indices_by_projected_location:
      path_segment, _ = self.GetPathSegmentAndSuffix(
          location, projected_location)
      if path_segment:
        return True

    return False

  def _Open(self, mode='rb'):
    """Opens the file system defined by path specification.

    Args:
      mode (Optional[str]): file access mode. The default is 'rb' which
          represents read-only binary.

    Raises:
      AccessError: if the access to open the file was denied.
      IOError: if the file system could not be opened.
      OSError: if the file system could not be opened.
      PathSpecError: if the path specification is incorrect.
      ValueError: if the path specification is invalid.
    """
    if not self._path_spec.HasParent():
      raise errors.PathSpecError(
          'Unsupported path specification without parent.')

    file_object = resolver.Resolver.OpenFileObject(
        self._path_spec.parent, resolver_context=self._resolver_context)

    # Set the file offset to 0 because tarfile.open() does not.
    file_object.seek(0, os.SEEK_SET)

    # Explicitly tell tarfile not to use compression. Compression should be
    # handled by the file-like object.
    try:
      tar_file = tarfile.open(mode='r:', fileobj=file_object)  # pylint: disable=consider-using-with
    except tarfile.ReadError as exception:
      raise IOError(exception)

    self._file_object = file_object
    self._tar_file = tar_file
    self._tar_infos = list(tar_file.getmembers())

    for tar_info_index, tar_info in enumerate(self._tar_infos):
      stored_location = getattr(tar_info, 'name', None)
      if not stored_location:
        continue

      self._tar_info_indices_by_stored_location.setdefault(
          stored_location, []).append(tar_info_index)

      projected_location = self._GetProjectedLocation(stored_location)
      self._tar_info_indices_by_projected_location.setdefault(
          projected_location, []).append(tar_info_index)

  def _GetTARInfoByPathSpec(self, path_spec):
    """Retrieves TAR info for an exact or projected path specification."""
    entry_index = getattr(path_spec, 'entry_index', None)
    stored_location = getattr(path_spec, 'stored_location', None)
    location = getattr(path_spec, 'location', None)

    if entry_index is not None:
      tar_infos = self._tar_file.getmembers()
      if entry_index < 0 or entry_index >= len(tar_infos):
        return None

      tar_info = tar_infos[entry_index]
      if (stored_location is not None and
          getattr(tar_info, 'name', None) != stored_location):
        return None
      return tar_info

    if stored_location is not None:
      try:
        return self._tar_file.getmember(stored_location)
      except KeyError:
        return None

    if location is None or len(location) <= 1:
      return None

    for candidate in (location, location[1:]):
      try:
        return self._tar_file.getmember(candidate)
      except KeyError:
        continue

    return None

  def FileEntryExistsByPathSpec(self, path_spec):
    """Determines if a file entry for a path specification exists.

    Args:
      path_spec (PathSpec): path specification.

    Returns:
      bool: True if the file entry exists.
    """
    location = getattr(path_spec, 'location', None)

    if (location is None or
        not location.startswith(self.LOCATION_ROOT)):
      return False

    if len(location) == 1:
      return True

    tar_info_indices = self._GetTARInfoIndicesByPathSpec(path_spec)
    if tar_info_indices:
      return True

    return self._HasDescendantByLocation(location)

  def GetFileEntryByPathSpec(self, path_spec):
    """Retrieves a file entry for a path specification.

    Args:
      path_spec (PathSpec): path specification.

    Returns:
      TARFileEntry: file entry or None.
    """
    if not self.FileEntryExistsByPathSpec(path_spec):
      return None

    location = getattr(path_spec, 'location', None)

    if len(location) == 1:
      return tar_file_entry.TARFileEntry(
          self._resolver_context, self, path_spec, is_root=True,
          is_virtual=True)

    tar_info_indices = self._GetTARInfoIndicesByPathSpec(path_spec)
    if tar_info_indices:
      if len(tar_info_indices) > 1:
        raise errors.PathSpecError('Ambiguous TAR path specification.')

      tar_info_index = tar_info_indices[0]
      path_spec = self._CreatePathSpecForTARInfo(
          getattr(path_spec, 'parent', None), tar_info_index)
      kwargs = {'tar_info': self._tar_infos[tar_info_index]}

    else:
      kwargs = {'is_virtual': True}

    return tar_file_entry.TARFileEntry(
        self._resolver_context, self, path_spec, **kwargs)

  def GetRootFileEntry(self):
    """Retrieves the root file entry.

    Returns:
      TARFileEntry: file entry.
    """
    path_spec = tar_path_spec.TARPathSpec(
        location=self.LOCATION_ROOT, parent=self._path_spec.parent)
    return self.GetFileEntryByPathSpec(path_spec)

  def GetTARFile(self):
    """Retrieves the TAR file.

    Returns:
      tarfile.TARFile: TAR file.
    """
    return self._tar_file

  def GetTARInfoByPathSpec(self, path_spec):
    """Retrieves the TAR info for a path specification.

    Args:
      path_spec (PathSpec): a path specification.

    Returns:
      tarfile.TARInfo: TAR info or None if it does not exist.

    Raises:
      PathSpecError: if the path specification is incorrect.
    """
    location = getattr(path_spec, 'location', None)
    if location is None:
      raise errors.PathSpecError('Path specification missing location.')

    if not location.startswith(self.LOCATION_ROOT):
      raise errors.PathSpecError('Invalid location in path specification.')

    if len(location) > 1:
      tar_info_indices = self._GetTARInfoIndicesByPathSpec(path_spec)
      if len(tar_info_indices) > 1:
        raise errors.PathSpecError('Ambiguous TAR path specification.')

      if tar_info_indices:
        return self._tar_infos[tar_info_indices[0]]

    return None
