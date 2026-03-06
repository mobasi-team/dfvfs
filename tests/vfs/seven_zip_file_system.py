#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the file system implementation using 7z."""

import unittest

from dfvfs.lib import definitions
from dfvfs.lib import errors
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver import context
from dfvfs.vfs import seven_zip_file_system

from tests import archive_test_lib
from tests import test_lib as shared_test_lib


class SevenZipFileSystemTest(shared_test_lib.BaseTestCase):
  """Tests the 7z file system."""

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
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=self._os_path_spec)

  def tearDown(self):
    """Cleans up the needed objects used throughout the test."""
    self._resolver_context.Empty()

  def testOpenAndClose(self):
    """Tests the open and close functionality."""
    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, self._seven_zip_path_spec)
    self.assertIsNotNone(file_system)

    file_system.Open()

  def testFileEntryExistsByPathSpec(self):
    """Tests file entry existence by path specification."""
    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, self._seven_zip_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/syslog',
        parent=self._os_path_spec)
    self.assertTrue(file_system.FileEntryExistsByPathSpec(path_spec))

    path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/bogus',
        parent=self._os_path_spec)
    self.assertFalse(file_system.FileEntryExistsByPathSpec(path_spec))

  def testGetFileEntryByPathSpec(self):
    """Tests the GetFileEntryByPathSpec function."""
    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, self._seven_zip_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/syslog',
        parent=self._os_path_spec)
    file_entry = file_system.GetFileEntryByPathSpec(path_spec)

    self.assertIsNotNone(file_entry)
    self.assertEqual(file_entry.name, 'syslog')

  def testGetFileEntryByPathSpecWithArchiveIdentity(self):
    """Tests archive-identity-aware 7z file entry lookup."""
    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('dup.txt', b'one'),
        ('dup.txt', b'two'),
        ('dir/child.txt', b'child')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    test_seven_zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=test_os_path_spec)

    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, test_seven_zip_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/dup.txt',
        stored_location='dup.txt', entry_index=1, parent=test_os_path_spec)
    file_entry = file_system.GetFileEntryByPathSpec(path_spec)

    self.assertIsNotNone(file_entry)
    self.assertEqual(file_entry.path_spec.entry_index, 1)
    self.assertEqual(file_entry.path_spec.stored_location, 'dup.txt')

  def testGetFileEntryByPathSpecOnAmbiguousProjectedPath(self):
    """Tests ambiguous 7z projected-path lookup fails loudly."""
    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('dup.txt', b'one'),
        ('dup.txt', b'two')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    test_seven_zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=test_os_path_spec)

    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, test_seven_zip_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/dup.txt',
        parent=test_os_path_spec)

    with self.assertRaises(errors.PathSpecError):
      file_system.GetFileEntryByPathSpec(path_spec)

  def testGetRootFileEntry(self):
    """Tests the get root file entry functionality."""
    file_system = seven_zip_file_system.SevenZipFileSystem(
        self._resolver_context, self._seven_zip_path_spec)
    self.assertIsNotNone(file_system)
    file_system.Open()

    file_entry = file_system.GetRootFileEntry()

    self.assertIsNotNone(file_entry)
    self.assertEqual(file_entry.name, '')


if __name__ == '__main__':
  unittest.main()
