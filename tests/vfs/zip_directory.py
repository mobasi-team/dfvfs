#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the directory implementation using the zipfile."""

import unittest

from dfvfs.lib import definitions
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver import context
from dfvfs.vfs import zip_directory
from dfvfs.vfs import zip_file_system

from tests import archive_test_lib
from tests import test_lib as shared_test_lib


class ZIPDirectoryTest(shared_test_lib.BaseTestCase):
  """Tests the ZIP extracted file directory."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    self._resolver_context = context.Context()
    test_path = self._GetTestFilePath(['syslog.zip'])
    self._SkipIfPathNotExists(test_path)

    self._os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=test_path)
    self._zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_ZIP, location='/', parent=self._os_path_spec)

    self._file_system = zip_file_system.ZipFileSystem(
        self._resolver_context, self._zip_path_spec)
    self._file_system.Open()

  def tearDown(self):
    """Cleans up the needed objects used throughout the test."""
    self._resolver_context.Empty()

  def testInitialize(self):
    """Tests the __init__ function."""
    directory = zip_directory.ZIPDirectory(
        self._file_system, self._zip_path_spec)

    self.assertIsNotNone(directory)

  def testEntriesGenerator(self):
    """Tests the _EntriesGenerator function."""
    directory = zip_directory.ZIPDirectory(
        self._file_system, self._zip_path_spec)

    self.assertIsNotNone(directory)

    entries = list(directory.entries)
    self.assertEqual(len(entries), 2)

  def testEntriesGeneratorOnPathologicalArchive(self):
    """Tests directory entry generation on pathological ZIP input."""
    test_path = archive_test_lib.CreateZIPArchive(self, [
        ('/missing.txt', b'alpha'),
        ('dup.txt', b'one'),
        ('dup.txt', b'two'),
        ('dir/child.txt', b'child')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=test_path)
    test_zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_ZIP, location='/',
        parent=test_os_path_spec)

    file_system = zip_file_system.ZipFileSystem(
        self._resolver_context, test_zip_path_spec)
    self.assertIsNotNone(file_system)

    file_system.Open()

    directory = zip_directory.ZIPDirectory(file_system, test_zip_path_spec)
    entries = list(directory.entries)

    entry_locations = [entry.location for entry in entries]
    self.assertIn('/missing.txt', entry_locations)
    self.assertEqual(entry_locations.count('/dup.txt'), 2)
    self.assertIn('/dir/', entry_locations)

    duplicate_entries = [
        entry for entry in entries if entry.location == '/dup.txt']
    self.assertEqual(
        [entry.entry_index for entry in duplicate_entries], [1, 2])

    missing_entry = next(
        entry for entry in entries if entry.location == '/missing.txt')
    self.assertEqual(missing_entry.stored_location, '/missing.txt')
    self.assertEqual(missing_entry.entry_index, 0)


if __name__ == '__main__':
  unittest.main()
