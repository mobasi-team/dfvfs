#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the TAR extracted file-like object."""

import unittest

from dfvfs.file_io import tar_file_io
from dfvfs.lib import definitions
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver import context

from tests import archive_test_lib
from tests.file_io import test_lib


class TARFileTest(test_lib.SylogTestCase):
  """The unit test for a TAR extracted file-like object."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    super(TARFileTest, self).setUp()
    self._resolver_context = context.Context()
    test_path = self._GetTestFilePath(['syslog.tar'])
    self._SkipIfPathNotExists(test_path)

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=test_path)
    self._tar_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_TAR, location='/syslog',
        parent=test_os_path_spec)

  def tearDown(self):
    """Cleans up the needed objects used throughout the test."""
    self._resolver_context.Empty()

  def testOpenClosePathSpec(self):
    """Test the open and close functionality using a path specification."""
    file_object = tar_file_io.TARFile(
        self._resolver_context, self._tar_path_spec)
    file_object.Open()

    self._TestGetSizeFileObject(file_object)

  def testSeek(self):
    """Test the seek functionality."""
    file_object = tar_file_io.TARFile(
        self._resolver_context, self._tar_path_spec)
    file_object.Open()

    self._TestSeekFileObject(file_object)

  def testRead(self):
    """Test the read functionality."""
    file_object = tar_file_io.TARFile(
        self._resolver_context, self._tar_path_spec)
    file_object.Open()

    self._TestReadFileObject(file_object)

  def testReadOnDistinctDuplicateMembers(self):
    """Tests duplicate TAR members are readable by exact identity."""
    test_path = archive_test_lib.CreateTARArchive(self, [
        ('dup.txt', b'one'),
        ('dup.txt', b'two')])

    test_os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location=test_path)
    first_tar_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_TAR, location='/dup.txt',
        stored_location='dup.txt', entry_index=0, parent=test_os_path_spec)
    second_tar_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_TAR, location='/dup.txt',
        stored_location='dup.txt', entry_index=1, parent=test_os_path_spec)

    first_file_object = tar_file_io.TARFile(
        self._resolver_context, first_tar_path_spec)
    first_file_object.Open()
    self.assertEqual(first_file_object.read(), b'one')

    second_file_object = tar_file_io.TARFile(
        self._resolver_context, second_tar_path_spec)
    second_file_object.Open()
    self.assertEqual(second_file_object.read(), b'two')


if __name__ == '__main__':
  unittest.main()
