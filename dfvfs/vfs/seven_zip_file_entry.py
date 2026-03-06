# -*- coding: utf-8 -*-
"""The 7z file entry implementation."""

import stat

from dfvfs.lib import definitions
from dfvfs.lib import errors
from dfvfs.path import seven_zip_path_spec
from dfvfs.vfs import attribute
from dfvfs.vfs import file_entry
from dfvfs.vfs import seven_zip_directory


class SevenZipFileEntry(file_entry.FileEntry):
  """File system file entry that uses py7zr."""

  TYPE_INDICATOR = definitions.TYPE_INDICATOR_SEVENZIP

  def __init__(
      self, resolver_context, file_system, path_spec, is_root=False,
      is_virtual=False, archive_file=None):
    """Initializes the file entry.

    Args:
      resolver_context (Context): resolver context.
      file_system (FileSystem): file system.
      path_spec (PathSpec): path specification.
      is_root (Optional[bool]): True if the file entry is the root file entry.
      is_virtual (Optional[bool]): True if the file entry is virtual.
      archive_file (Optional[ArchiveFile]): archive file metadata.

    Raises:
      BackEndError: when the archive file is missing in a non-virtual entry.
    """
    if not is_virtual and archive_file is None:
      archive_file = file_system.GetArchiveFileByPathSpec(path_spec)
    if not is_virtual and archive_file is None:
      raise errors.BackEndError(
          'Missing 7z archive file in non-virtual file entry.')

    super(SevenZipFileEntry, self).__init__(
        resolver_context, file_system, path_spec, is_root=is_root,
        is_virtual=is_virtual)
    self._archive_file = archive_file

    if self._is_virtual or getattr(self._archive_file, 'is_directory', False):
      self.entry_type = definitions.FILE_ENTRY_TYPE_DIRECTORY
    elif getattr(self._archive_file, 'is_symlink', False):
      self.entry_type = definitions.FILE_ENTRY_TYPE_LINK
    elif getattr(self._archive_file, 'is_socket', False):
      self.entry_type = definitions.FILE_ENTRY_TYPE_SOCKET
    elif getattr(self._archive_file, 'st_fmt', None) == stat.S_IFIFO:
      self.entry_type = definitions.FILE_ENTRY_TYPE_PIPE
    elif getattr(self._archive_file, 'is_file', False):
      self.entry_type = definitions.FILE_ENTRY_TYPE_FILE

  def _GetDirectory(self):
    """Retrieves a directory.

    Returns:
      SevenZipDirectory: a directory.
    """
    if self.entry_type != definitions.FILE_ENTRY_TYPE_DIRECTORY:
      return None

    return seven_zip_directory.SevenZipDirectory(self._file_system, self.path_spec)

  def _GetStatAttribute(self):
    """Retrieves a stat attribute.

    Returns:
      StatAttribute: a stat attribute or None if not available.
    """
    stat_attribute = attribute.StatAttribute()
    stat_attribute.mode = getattr(self._archive_file, 'posix_mode', None)
    stat_attribute.size = getattr(self._archive_file, 'uncompressed', None)
    stat_attribute.type = self.entry_type
    return stat_attribute

  def _GetSubFileEntries(self):
    """Retrieves sub file entries.

    Yields:
      SevenZipFileEntry: a sub file entry.
    """
    if self._directory is None:
      self._directory = self._GetDirectory()

    if self._directory:
      for path_spec in self._directory.entries:
        kwargs = {}
        try:
          kwargs['archive_file'] = self._file_system.GetArchiveFileByPathSpec(
              path_spec)
        except errors.PathSpecError:
          kwargs['is_virtual'] = True

        if kwargs.get('archive_file') is None:
          kwargs['is_virtual'] = True
          kwargs.pop('archive_file', None)

        yield SevenZipFileEntry(
            self._resolver_context, self._file_system, path_spec, **kwargs)

  @property
  def modification_time(self):
    """datetime: modification time or None if not available."""
    modification_time = getattr(self._archive_file, 'lastwritetime', None)
    if modification_time is None:
      return None

    as_datetime = getattr(modification_time, 'as_datetime', None)
    if callable(as_datetime):
      try:
        return as_datetime()
      except (OverflowError, ValueError):
        return None

    return modification_time

  @property
  def name(self):
    """str: name of the file entry, without the full path."""
    path = getattr(self.path_spec, 'location', None)
    if path is not None and not isinstance(path, str):
      try:
        path = path.decode(self._file_system.encoding)
      except UnicodeDecodeError:
        path = None

    return self._file_system.BasenamePath(path)

  @property
  def size(self):
    """int: size of the file entry in bytes or None if not available."""
    return getattr(self._archive_file, 'uncompressed', None)

  def GetArchiveFile(self):
    """Retrieves the archive file object."""
    if not self._archive_file:
      self._archive_file = self._file_system.GetArchiveFileByPathSpec(
          self.path_spec)

    return self._archive_file

  def GetParentFileEntry(self):
    """Retrieves the parent file entry.

    Returns:
      SevenZipFileEntry: parent file entry or None.
    """
    location = getattr(self.path_spec, 'location', None)
    if location is None:
      return None

    parent_location = self._file_system.DirnamePath(location)
    if parent_location is None:
      return None

    if parent_location == '':
      parent_location = self._file_system.PATH_SEPARATOR
      is_root = True
      is_virtual = True
    else:
      is_root = False
      is_virtual = False

    parent_path_spec = getattr(self.path_spec, 'parent', None)
    path_spec = seven_zip_path_spec.SevenZipPathSpec(
        location=parent_location, parent=parent_path_spec)

    if not is_virtual:
      try:
        is_virtual = self._file_system.GetArchiveFileByPathSpec(path_spec) is None
      except errors.PathSpecError:
        is_virtual = True

    return SevenZipFileEntry(
        self._resolver_context, self._file_system, path_spec, is_root=is_root,
        is_virtual=is_virtual)
