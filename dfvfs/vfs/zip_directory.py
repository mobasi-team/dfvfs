# -*- coding: utf-8 -*-
"""The ZIP directory implementation."""

from dfvfs.path import zip_path_spec
from dfvfs.vfs import directory


class ZIPDirectory(directory.Directory):
  """File system directory that uses zipfile."""

  def _EntriesGenerator(self):
    """Retrieves directory entries.

    Since a directory can contain a vast number of entries using
    a generator is more memory efficient.

    Yields:
      ZipPathSpec: a path specification.
    """
    location = getattr(self.path_spec, 'location', None)

    if location and location.startswith(self._file_system.PATH_SEPARATOR):
      # Set of top level sub directories that have been yielded.
      processed_directories = set()

      zip_file = self._file_system.GetZipFile()
      for zip_info_index, zip_info in enumerate(zip_file.infolist()):
        stored_location = getattr(zip_info, 'filename', None)
        if stored_location is not None and not isinstance(stored_location, str):
          try:
            stored_location = stored_location.decode(self._file_system.encoding)
          except UnicodeDecodeError:
            stored_location = None

        if not stored_location:
          continue

        projected_location = self._file_system._GetProjectedLocation(
            stored_location)

        path_segment, suffix = self._file_system.GetPathSegmentAndSuffix(
            location, projected_location)
        if not path_segment:
          continue

        # Some times the ZIP file lacks directories, therefore we will
        # provide virtual ones.
        if suffix:
          path_spec_location = self._file_system.JoinPath([
              location, path_segment])
          is_directory = True
        else:
          path_spec_location = projected_location
          is_directory = stored_location.endswith('/')

        if is_directory:
          if path_spec_location in processed_directories:
            continue
          processed_directories.add(path_spec_location)
          if not path_spec_location.endswith(self._file_system.PATH_SEPARATOR):
            # Restore / at end path to indicate a directory.
            path_spec_location += self._file_system.PATH_SEPARATOR

        yield zip_path_spec.ZipPathSpec(
            location=path_spec_location, parent=self.path_spec.parent,
            entry_index=zip_info_index if not suffix else None,
            stored_location=stored_location if not suffix else None)
