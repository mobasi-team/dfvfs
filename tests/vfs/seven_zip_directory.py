#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the directory implementation using 7z."""

import unittest

from dfvfs.lib import definitions
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver import context
from dfvfs.vfs import seven_zip_directory
from dfvfs.vfs import seven_zip_file_system

from tests import archive_test_lib
from tests import test_lib as shared_test_lib


class SevenZipDirectoryTest(shared_test_lib.BaseTestCase):
  """Tests the 7z directory."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    self._resolver_context = context.Context()
    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('dup.txt', b'one'),
        ('dup.txt', b'two'),
        ('dir/child.txt', b'child')])

    self._os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    self._seven_zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=self._os_path_spec)

    self._file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, self._seven_zip_path_spec)
    self._file_system.Open()

  def tearDown(self):
    """Cleans up the needed objects used throughout the test."""
    self._resolver_context.Empty()

  def testEntries(self):
    """Tests the directory entries iterator."""
    directory = seven_zip_directory.SevenZipDirectory(
        self._file_system, self._seven_zip_path_spec)

    entries = list(directory.entries)
    entry_locations = [path_spec.location for path_spec in entries]

    self.assertEqual(entry_locations.count('/dup.txt'), 2)
    self.assertIn('/dir', entry_locations)

    duplicate_entries = [
        path_spec for path_spec in entries if path_spec.location == '/dup.txt']
    self.assertEqual(
        [path_spec.entry_index for path_spec in duplicate_entries], [0, 1])

    directory_entry = next(
        path_spec for path_spec in entries if path_spec.location == '/dir')
    self.assertIsNone(directory_entry.entry_index)
    self.assertIsNone(directory_entry.stored_location)


if __name__ == '__main__':
  unittest.main()
