#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the file entry implementation using 7z."""

import datetime
import unittest

from dfvfs.lib import definitions
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver import context
from dfvfs.vfs import seven_zip_file_entry
from dfvfs.vfs import seven_zip_file_system

from tests import archive_test_lib
from tests import test_lib as shared_test_lib


class SevenZipFileEntryTest(shared_test_lib.BaseTestCase):
  """Tests the 7z file entry."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    self._resolver_context = context.Context()

    test_path = self._GetTestFilePath(['syslog'])
    self._SkipIfPathNotExists(test_path)
    with open(test_path, 'rb') as file_object:
      test_data = file_object.read()

    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('syslog', test_data)])

    self._os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    self._seven_zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/syslog',
        parent=self._os_path_spec)

    self._file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, self._seven_zip_path_spec)
    self._file_system.Open()

  def tearDown(self):
    """Cleans up the needed objects used throughout the test."""
    self._resolver_context.Empty()

  def testIntialize(self):
    """Tests the __init__ function."""
    archive_file = self._file_system.GetArchiveFileByPathSpec(
        self._seven_zip_path_spec)
    file_entry = seven_zip_file_entry.SevenZipFileEntry(
        self._resolver_context, self._file_system, self._seven_zip_path_spec,
        archive_file=archive_file)

    self.assertIsNotNone(file_entry)

  def testName(self):
    """Tests the name property."""
    file_entry = self._file_system.GetFileEntryByPathSpec(
        self._seven_zip_path_spec)
    self.assertIsNotNone(file_entry)
    self.assertEqual(file_entry.name, 'syslog')

  def testSize(self):
    """Tests the size property."""
    file_entry = self._file_system.GetFileEntryByPathSpec(
        self._seven_zip_path_spec)
    self.assertIsNotNone(file_entry)
    self.assertEqual(file_entry.size, 1247)

  def testModificationTime(self):
    """Tests the modification_time property."""
    file_entry = self._file_system.GetFileEntryByPathSpec(
        self._seven_zip_path_spec)
    self.assertIsNotNone(file_entry)

    modification_time = file_entry.modification_time

    self.assertIsInstance(modification_time, datetime.datetime)
    self.assertIsNotNone(modification_time.tzinfo)

  def testGetParentFileEntry(self):
    """Tests the GetParentFileEntry function."""
    file_entry = self._file_system.GetFileEntryByPathSpec(
        self._seven_zip_path_spec)
    self.assertIsNotNone(file_entry)

    parent_file_entry = file_entry.GetParentFileEntry()
    self.assertIsNotNone(parent_file_entry)
    self.assertEqual(parent_file_entry.name, '')

  def testGetParentFileEntryOnVirtualDirectory(self):
    """Tests parent resolution for a missing 7z directory entry."""
    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('dir/child.txt', b'child')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    child_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/dir/child.txt',
        parent=test_os_path_spec)

    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, child_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    file_entry = file_system.GetFileEntryByPathSpec(child_path_spec)
    self.assertIsNotNone(file_entry)

    parent_file_entry = file_entry.GetParentFileEntry()
    self.assertIsNotNone(parent_file_entry)
    self.assertEqual(parent_file_entry.name, 'dir')
    self.assertTrue(parent_file_entry.IsDirectory())
    self.assertTrue(parent_file_entry.IsVirtual())

  def testSubFileEntriesOnPathologicalArchive(self):
    """Tests sub file entries on pathological 7z input."""
    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('dup.txt', b'one'),
        ('dup.txt', b'two'),
        ('dir/child.txt', b'child')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    root_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=test_os_path_spec)

    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, root_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    file_entry = file_system.GetFileEntryByPathSpec(root_path_spec)
    self.assertIsNotNone(file_entry)

    sub_file_entries = list(file_entry.sub_file_entries)
    sub_file_entry_names = [sub_file_entry.name for sub_file_entry in sub_file_entries]

    self.assertEqual(sub_file_entry_names.count('dup.txt'), 2)

    duplicate_entries = [
        sub_file_entry for sub_file_entry in sub_file_entries
        if sub_file_entry.name == 'dup.txt']
    self.assertEqual(
        [sub_file_entry.path_spec.entry_index for sub_file_entry in duplicate_entries],
        [0, 1])

    directory_entry = next(
        sub_file_entry for sub_file_entry in sub_file_entries
        if sub_file_entry.name == 'dir')
    self.assertTrue(directory_entry.IsVirtual())
    self._assertSubFileEntries(directory_entry, ['child.txt'])


if __name__ == '__main__':
  unittest.main()
