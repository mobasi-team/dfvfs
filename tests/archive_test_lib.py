#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared helpers for archive-backed tests."""

import io
import os
import shutil
import tarfile
import tempfile
import zipfile


def _CreateArchivePath(test_case, filename):
  """Creates a temporary archive path."""
  temporary_directory = tempfile.mkdtemp()
  test_case.addCleanup(shutil.rmtree, temporary_directory)
  return os.path.join(temporary_directory, filename)


def CreateTARArchive(test_case, members):
  """Creates a TAR archive for testing.

  Args:
    test_case (unittest.TestCase): test case.
    members (list[tuple[str, bytes]]): archive members.

  Returns:
    str: path of the TAR archive.
  """
  archive_path = _CreateArchivePath(test_case, 'archive.tar')

  with tarfile.open(archive_path, mode='w') as tar_file:
    for name, data in members:
      member_data = io.BytesIO(data)
      tar_info = tarfile.TarInfo(name=name)
      tar_info.size = len(data)
      tar_file.addfile(tar_info, fileobj=member_data)

  return archive_path


def CreateZIPArchive(test_case, members):
  """Creates a ZIP archive for testing.

  Args:
    test_case (unittest.TestCase): test case.
    members (list[tuple[str, bytes]]): archive members.

  Returns:
    str: path of the ZIP archive.
  """
  archive_path = _CreateArchivePath(test_case, 'archive.zip')

  with zipfile.ZipFile(archive_path, mode='w') as zip_file:
    for name, data in members:
      zip_file.writestr(name, data)

  return archive_path
