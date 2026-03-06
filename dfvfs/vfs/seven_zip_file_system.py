# -*- coding: utf-8 -*-
"""The 7z file system implementation."""

from py7zr import io as py7zr_io
import py7zr

from dfvfs.lib import definitions
from dfvfs.lib import errors
from dfvfs.path import seven_zip_path_spec
from dfvfs.resolver import resolver
from dfvfs.vfs import file_system
from dfvfs.vfs import seven_zip_file_entry


class SevenZipFileSystem(file_system.FileSystem):
  """File system that uses py7zr."""

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_SEVENZIP

  def __init__(self, resolver_context, path_spec, encoding='utf-8'):
    """Initializes a file system.

    Args:
      resolver_context (Context): a resolver context.
      path_spec (PathSpec): a path specification.
      encoding (Optional[str]): encoding of the file entry name.
    """
    super(SevenZipFileSystem, self).__init__(resolver_context, path_spec)
    self._archive_files = []
    self._archive_file_indices_by_projected_location = {}
    self._archive_file_indices_by_stored_location = {}
    self._file_object = None
    self._seven_zip_source_file_object = None
    self._seven_zip_file = None
    self.encoding = encoding

  def _Close(self):
    """Closes the file system object.

    Raises:
      IOError: if the close failed.
    """
    self._seven_zip_file.close()
    self._seven_zip_file = None
    self._archive_files = []
    self._archive_file_indices_by_projected_location = {}
    self._archive_file_indices_by_stored_location = {}
    self._file_object = None
    self._seven_zip_source_file_object = None

  def _CreatePathSpecForArchiveFile(self, parent_path_spec, archive_file_index):
    """Creates a path specification for an archive file index."""
    archive_file = self._archive_files[archive_file_index]
    stored_location = getattr(archive_file, 'filename', None)
    location = self._GetProjectedLocation(stored_location)

    return seven_zip_path_spec.SevenZipPathSpec(
        location=location, parent=parent_path_spec,
        entry_index=archive_file_index, stored_location=stored_location)

  def _GetArchiveFileIndicesByPathSpec(self, path_spec):
    """Retrieves archive file indices for a path specification."""
    entry_index = getattr(path_spec, 'entry_index', None)
    stored_location = getattr(path_spec, 'stored_location', None)
    location = getattr(path_spec, 'location', None)

    if entry_index is not None:
      if entry_index < 0 or entry_index >= len(self._archive_files):
        return []

      if stored_location is not None:
        archive_file = self._archive_files[entry_index]
        if getattr(archive_file, 'filename', None) != stored_location:
          return []

      return [entry_index]

    if stored_location is not None:
      return list(self._archive_file_indices_by_stored_location.get(
          stored_location, []))

    if location is None:
      return []

    return list(self._archive_file_indices_by_projected_location.get(
        location, []))

  def _GetProjectedLocation(self, stored_location):
    """Retrieves the projected location for a stored 7z location."""
    if not stored_location:
      return self.LOCATION_ROOT

    return self.JoinPath([stored_location.rstrip(self.PATH_SEPARATOR)])

  def _HasDescendantByLocation(self, location):
    """Determines if a projected location has descendants."""
    for projected_location in self._archive_file_indices_by_projected_location:
      path_segment, _ = self.GetPathSegmentAndSuffix(
          location, projected_location)
      if path_segment:
        return True

    return False

  def _Open(self, mode='rb'):
    """Opens the file system object defined by path specification.

    Args:
      mode (Optional[str]): file access mode. The default is 'rb' which
          represents read-only binary.

    Raises:
      AccessError: if the access to open the file was denied.
      BackEndError: if there was an error opening the 7z file.
      IOError: if the file system object could not be opened.
      PathSpecError: if the path specification is incorrect.
      ValueError: if the path specification is invalid.
    """
    if not self._path_spec.HasParent():
      raise errors.PathSpecError(
          'Unsupported path specification without parent.')

    file_object = resolver.Resolver.OpenFileObject(
        self._path_spec.parent, resolver_context=self._resolver_context)
    seven_zip_source_file_object = getattr(file_object, '_file_object', None)
    if seven_zip_source_file_object is None:
      seven_zip_source_file_object = file_object

    try:
      seven_zip_file = py7zr.SevenZipFile(seven_zip_source_file_object, mode='r')
    except py7zr.Bad7zFile as exception:
      raise errors.BackEndError(exception)

    self._file_object = file_object
    self._seven_zip_source_file_object = seven_zip_source_file_object
    self._seven_zip_file = seven_zip_file
    self._archive_files = list(seven_zip_file.files)

    for archive_file_index, archive_file in enumerate(self._archive_files):
      stored_location = getattr(archive_file, 'filename', None)
      if not stored_location:
        continue

      self._archive_file_indices_by_stored_location.setdefault(
          stored_location, []).append(archive_file_index)

      projected_location = self._GetProjectedLocation(stored_location)
      self._archive_file_indices_by_projected_location.setdefault(
          projected_location, []).append(archive_file_index)

  def FileEntryExistsByPathSpec(self, path_spec):
    """Determines if a file entry for a path specification exists.

    Args:
      path_spec (PathSpec): path specification of the file entry.

    Returns:
      bool: True if the file entry exists.
    """
    location = getattr(path_spec, 'location', None)

    if (location is None or
        not location.startswith(self.LOCATION_ROOT)):
      return False

    if len(location) == 1:
      return True

    if self._GetArchiveFileIndicesByPathSpec(path_spec):
      return True

    return self._HasDescendantByLocation(location)

  def GetArchiveFileByPathSpec(self, path_spec):
    """Retrieves an archive file for a path specification.

    Args:
      path_spec (PathSpec): a path specification.

    Returns:
      ArchiveFile: an archive file object or None if not available.

    Raises:
      PathSpecError: if the path specification is incorrect.
    """
    archive_file_indices = self._GetArchiveFileIndicesByPathSpec(path_spec)
    if not archive_file_indices:
      return None

    if len(archive_file_indices) > 1:
      raise errors.PathSpecError('Ambiguous 7z path specification.')

    return self._archive_files[archive_file_indices[0]]

  def GetFileEntryByPathSpec(self, path_spec):
    """Retrieves a file entry for a path specification.

    Args:
      path_spec (PathSpec): a path specification.

    Returns:
      SevenZipFileEntry: a file entry or None.
    """
    if not self.FileEntryExistsByPathSpec(path_spec):
      return None

    location = getattr(path_spec, 'location', None)

    if len(location) == 1:
      return seven_zip_file_entry.SevenZipFileEntry(
          self._resolver_context, self, path_spec, is_root=True,
          is_virtual=True)

    archive_file_indices = self._GetArchiveFileIndicesByPathSpec(path_spec)
    if archive_file_indices:
      if len(archive_file_indices) > 1:
        raise errors.PathSpecError('Ambiguous 7z path specification.')

      archive_file_index = archive_file_indices[0]
      path_spec = self._CreatePathSpecForArchiveFile(
          getattr(path_spec, 'parent', None), archive_file_index)
      kwargs = {'archive_file': self._archive_files[archive_file_index]}

    else:
      kwargs = {'is_virtual': True}

    return seven_zip_file_entry.SevenZipFileEntry(
        self._resolver_context, self, path_spec, **kwargs)

  def GetRootFileEntry(self):
    """Retrieves the root file entry.

    Returns:
      SevenZipFileEntry: a file entry or None.
    """
    path_spec = seven_zip_path_spec.SevenZipPathSpec(
        location=self.LOCATION_ROOT, parent=self._path_spec.parent)
    return self.GetFileEntryByPathSpec(path_spec)

  def GetSevenZipFile(self):
    """Retrieves the py7zr SevenZipFile object."""
    return self._seven_zip_file

  def ReadArchiveFile(self, archive_file):
    """Reads a specific archive file by exact archive identity."""
    if archive_file is None:
      return None

    output_name = getattr(archive_file, 'filename', None)
    if output_name is None:
      return None

    uncompressed_size = max(getattr(archive_file, 'uncompressed', 0), 1)
    factory = py7zr_io.BytesIOFactory(limit=uncompressed_size)

    self._seven_zip_file.reset()

    for candidate in self._archive_files:
      if candidate.id == archive_file.id:
        file_like_object = py7zr_io.MemIO(output_name, factory)
      else:
        file_like_object = None
      self._seven_zip_file.worker.register_filelike(
          candidate.id, file_like_object)

    self._seven_zip_file.worker.extract(
        self._seven_zip_file.fp, None, parallel=False, skip_notarget=False)

    if output_name not in factory.products:
      return b''

    file_object = factory.get(output_name)
    file_object.seek(0)
    return file_object.read()
