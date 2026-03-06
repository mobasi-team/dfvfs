# -*- coding: utf-8 -*-
"""The 7z directory implementation."""

from dfvfs.path import seven_zip_path_spec
from dfvfs.vfs import directory


class SevenZipDirectory(directory.Directory):
  """File system directory that uses py7zr."""

  def _EntriesGenerator(self):
    """Retrieves directory entries.

    Yields:
      SevenZipPathSpec: a path specification.
    """
    location = getattr(self.path_spec, 'location', None)

    if location and location.startswith(self._file_system.PATH_SEPARATOR):
      processed_directories = set()

      seven_zip_file = self._file_system.GetSevenZipFile()
      for archive_file_index, archive_file in enumerate(seven_zip_file.files):
        stored_location = getattr(archive_file, 'filename', None)
        if not stored_location:
          continue

        projected_location = self._file_system._GetProjectedLocation(
            stored_location)

        path_segment, suffix = self._file_system.GetPathSegmentAndSuffix(
            location, projected_location)
        if not path_segment:
          continue

        if suffix:
          path_spec_location = self._file_system.JoinPath([
              location, path_segment])
          is_directory = True

        else:
          path_spec_location = projected_location
          is_directory = archive_file.is_directory

        if is_directory:
          if path_spec_location in processed_directories:
            continue
          processed_directories.add(path_spec_location)

        yield seven_zip_path_spec.SevenZipPathSpec(
            location=path_spec_location, parent=self.path_spec.parent,
            entry_index=archive_file_index if not suffix else None,
            stored_location=stored_location if not suffix else None)
