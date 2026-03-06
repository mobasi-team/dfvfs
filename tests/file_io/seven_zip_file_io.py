#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the 7z extracted file-like object."""

import unittest

from dfvfs.file_io import seven_zip_file_io
from dfvfs.lib import definitions
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver import context

from tests import archive_test_lib
from tests.file_io import test_lib


class SevenZipFileTest(test_lib.SylogTestCase):
  """Tests a 7z extracted file-like object."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    super(SevenZipFileTest, self).setUp()
    self._resolver_context = context.Context()

    test_path = self._GetTestFilePath(['syslog'])
    self._SkipIfPathNotExists(test_path)
    with open(test_path, 'rb') as file_object:
      test_data = file_object.read()

    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('syslog', test_data)])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    self._seven_zip_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/syslog',
        parent=test_os_path_spec)

  def tearDown(self):
    """Cleans up the needed objects used throughout the test."""
    self._resolver_context.Empty()

  def testOpenClosePathSpec(self):
    """Tests the open and close functionality using a path specification."""
    file_object = seven_zip_file_io.SevenZipFile(
        self._resolver_context, self._seven_zip_path_spec)
    file_object.Open()

    self._TestGetSizeFileObject(file_object)

  def testSeek(self):
    """Tests the seek functionality."""
    file_object = seven_zip_file_io.SevenZipFile(
        self._resolver_context, self._seven_zip_path_spec)
    file_object.Open()

    self._TestSeekFileObject(file_object)

  def testRead(self):
    """Tests the read functionality."""
    file_object = seven_zip_file_io.SevenZipFile(
        self._resolver_context, self._seven_zip_path_spec)
    file_object.Open()

    self._TestReadFileObject(file_object)

  def testReadOnDistinctDuplicateMembers(self):
    """Tests duplicate 7z members are readable by exact identity."""
    archive_path = archive_test_lib.CreateSevenZipArchive(self, [
        ('dup.txt', b'one'),
        ('dup.txt', b'two')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=archive_path)
    first_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/dup.txt',
        stored_location='dup.txt', entry_index=0, parent=test_os_path_spec)
    second_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/dup.txt',
        stored_location='dup.txt', entry_index=1, parent=test_os_path_spec)

    first_file_object = seven_zip_file_io.SevenZipFile(
        self._resolver_context, first_path_spec)
    first_file_object.Open()
    self.assertEqual(first_file_object.read(), b'one')

    second_file_object = seven_zip_file_io.SevenZipFile(
        self._resolver_context, second_path_spec)
    second_file_object.Open()
    self.assertEqual(second_file_object.read(), b'two')


if __name__ == '__main__':
  unittest.main()
