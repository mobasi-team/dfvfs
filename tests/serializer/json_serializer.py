#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the serializer object implementation using JSON."""

import os
import unittest

from dfvfs.path import bde_path_spec
from dfvfs.path import os_path_spec
from dfvfs.path import qcow_path_spec
from dfvfs.path import tsk_path_spec
from dfvfs.path import vshadow_path_spec
from dfvfs.path import zip_path_spec
from dfvfs.serializer import json_serializer as serializer

from tests import test_lib as shared_test_lib


class JsonPathSpecSerializerTest(shared_test_lib.BaseTestCase):
  """Tests for the JSON path specification serializer."""

  def setUp(self):
    """Sets up the needed objects used throughout the test."""
    test_file = self._GetTestFilePath(['ext2.qcow2'])
    self._os_path_spec = os_path_spec.OSPathSpec(location=test_file)
    self._qcow_path_spec = qcow_path_spec.QCOWPathSpec(
        parent=self._os_path_spec)
    self._vshadow_path_spec = vshadow_path_spec.VShadowPathSpec(
        store_index=1, parent=self._qcow_path_spec)
    self._tsk_path_spec = tsk_path_spec.TSKPathSpec(
        inode=16, location='/a_directory/another_file',
        parent=self._vshadow_path_spec)

    self._tsk_path_spec_dict = {
        'inode': 16,
        'location': '/a_directory/another_file',
        'parent': {
            'store_index': 1,
            'parent': {
                'parent': {
                    'location': os.path.abspath(test_file)}
            }
        }
    }

  def testReadAndWriteSerialized(self):
    """Test the ReadSerialized and WriteSerialized function."""
    serialized_path_spec = serializer.JsonPathSpecSerializer.WriteSerialized(
        self._tsk_path_spec)

    self.assertIsNotNone(serialized_path_spec)

    path_spec = serializer.JsonPathSpecSerializer.ReadSerialized(
        serialized_path_spec)

    self.assertIsNotNone(path_spec)

    path_spec_dict = path_spec.CopyToDict()
    self.assertEqual(
        sorted(path_spec_dict.items()),
        sorted(self._tsk_path_spec_dict.items()))

  def testReadAndWriteSerializedArchiveIdentity(self):
    """Tests JSON serialization of archive member identity fields."""
    test_file = self._GetTestFilePath(['syslog.zip'])
    self._SkipIfPathNotExists(test_file)

    os_path_spec_object = os_path_spec.OSPathSpec(location=test_file)
    test_path_spec = zip_path_spec.ZipPathSpec(
        location='/syslog', stored_location='syslog', entry_index=3,
        parent=os_path_spec_object)

    serialized_path_spec = serializer.JsonPathSpecSerializer.WriteSerialized(
        test_path_spec)

    self.assertIsNotNone(serialized_path_spec)

    path_spec = serializer.JsonPathSpecSerializer.ReadSerialized(
        serialized_path_spec)

    self.assertIsNotNone(path_spec)
    self.assertEqual(path_spec.location, '/syslog')
    self.assertEqual(path_spec.stored_location, 'syslog')
    self.assertEqual(path_spec.entry_index, 3)

  def testWriteSerializedRedactsSensitiveAttributes(self):
    """Tests JSON serialization redacts sensitive attributes by default."""
    test_path_spec = bde_path_spec.BDEPathSpec(
        parent=self._os_path_spec, password='secret-password',
        recovery_password='secret-recovery', startup_key='secret-startup')

    serialized_path_spec = serializer.JsonPathSpecSerializer.WriteSerialized(
        test_path_spec)

    self.assertIsNotNone(serialized_path_spec)
    self.assertNotIn('secret-password', serialized_path_spec)
    self.assertNotIn('secret-recovery', serialized_path_spec)
    self.assertNotIn('secret-startup', serialized_path_spec)

    path_spec = serializer.JsonPathSpecSerializer.ReadSerialized(
        serialized_path_spec)

    self.assertIsNone(path_spec.password)
    self.assertIsNone(path_spec.recovery_password)
    self.assertIsNone(path_spec.startup_key)

  def testWriteSerializedWithSensitiveAttributes(self):
    """Tests JSON serialization can include sensitive attributes."""
    test_path_spec = bde_path_spec.BDEPathSpec(
        parent=self._os_path_spec, password='secret-password',
        recovery_password='secret-recovery', startup_key='secret-startup')

    serialized_path_spec = serializer.JsonPathSpecSerializer.WriteSerialized(
        test_path_spec, include_sensitive=True)

    self.assertIsNotNone(serialized_path_spec)
    self.assertIn('secret-password', serialized_path_spec)
    self.assertIn('secret-recovery', serialized_path_spec)
    self.assertIn('secret-startup', serialized_path_spec)

    path_spec = serializer.JsonPathSpecSerializer.ReadSerialized(
        serialized_path_spec)

    self.assertEqual(path_spec.password, 'secret-password')
    self.assertEqual(path_spec.recovery_password, 'secret-recovery')
    self.assertEqual(path_spec.startup_key, 'secret-startup')


if __name__ == '__main__':
  unittest.main()
