#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the 7z resolver helper implementation."""

import unittest

from dfvfs.lib import definitions
from dfvfs.lib import errors
from dfvfs.path import factory as path_spec_factory
from dfvfs.resolver_helpers import manager
from dfvfs.resolver_helpers import seven_zip_resolver_helper

from tests.resolver_helpers import test_lib


class SevenZipResolverHelperTest(test_lib.ResolverHelperTestCase):
  """Tests for the 7z resolver helper implementation."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    super(SevenZipResolverHelperTest, self).setUp()

    self._os_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_OS, location='/tmp/test.7z')

  def testInitialize(self):
    """Tests the resolver helper initialization."""
    resolver_helper_object = seven_zip_resolver_helper.SevenZipResolverHelper()

    self.assertIsNotNone(resolver_helper_object)
    self.assertEqual(
        resolver_helper_object.type_indicator,
        definitions.TYPE_INDICATOR_SEVENZIP)

  def testManagerRegistration(self):
    """Tests resolver helper registration with the manager."""
    resolver_helper_object = manager.ResolverHelperManager.GetHelper(
        definitions.TYPE_INDICATOR_SEVENZIP)

    self.assertIsNotNone(resolver_helper_object)
    self.assertIsInstance(
        resolver_helper_object, seven_zip_resolver_helper.SevenZipResolverHelper)

  def testNewFileObjectNotSupported(self):
    """Tests the skeleton resolver helper does not claim file support yet."""
    test_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=self._os_path_spec)

    resolver_helper_object = seven_zip_resolver_helper.SevenZipResolverHelper()

    with self.assertRaises(errors.NotSupported):
      resolver_helper_object.NewFileObject(self._resolver_context, test_path_spec)

  def testNewFileSystemNotSupported(self):
    """Tests the skeleton resolver helper does not claim VFS support yet."""
    test_path_spec = path_spec_factory.Factory.NewPathSpec(
        definitions.TYPE_INDICATOR_SEVENZIP, location='/',
        parent=self._os_path_spec)

    resolver_helper_object = seven_zip_resolver_helper.SevenZipResolverHelper()
    self._TestNewFileSystemRaisesNotSupported(
        resolver_helper_object, test_path_spec)


if __name__ == '__main__':
  unittest.main()
