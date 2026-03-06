#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the 7z path specification implementation."""

import unittest

from dfvfs.path import os_path_spec
from dfvfs.path import seven_zip_path_spec
from dfvfs.serializer import json_serializer as serializer

from tests.path import test_lib


class SevenZipPathSpecTest(test_lib.PathSpecTestCase):
  """Tests for the 7z path specification implementation."""

  def testInitialize(self):
    """Tests the path specification initialization."""
    path_spec = seven_zip_path_spec.SevenZipPathSpec(
        location='/test', parent=self._path_spec, stored_location='test',
        entry_index=1)

    self.assertIsNotNone(path_spec)
    self.assertEqual(path_spec.entry_index, 1)
    self.assertEqual(path_spec.stored_location, 'test')
    self.assertTrue(path_spec.IsArchive())

    with self.assertRaises(ValueError):
      seven_zip_path_spec.SevenZipPathSpec(location='/test', parent=None)

    with self.assertRaises(ValueError):
      seven_zip_path_spec.SevenZipPathSpec(location=None, parent=self._path_spec)

    with self.assertRaises(ValueError):
      seven_zip_path_spec.SevenZipPathSpec(
          location='/test', parent=self._path_spec, bogus='BOGUS')

  def testComparable(self):
    """Tests the path specification comparable property."""
    path_spec = seven_zip_path_spec.SevenZipPathSpec(
        location='/test', parent=self._path_spec, stored_location='test',
        entry_index=1)

    self.assertIsNotNone(path_spec)

    expected_comparable = '\n'.join([
        'type: TEST',
        'type: 7ZIP, location: /test, stored_location: test, '
        'entry_index: 1',
        ''])

    self.assertEqual(path_spec.comparable, expected_comparable)

    other_path_spec = seven_zip_path_spec.SevenZipPathSpec(
        location='/test', parent=self._path_spec, stored_location='test',
        entry_index=2)

    self.assertNotEqual(path_spec.comparable, other_path_spec.comparable)

  def testReadAndWriteSerialized(self):
    """Tests JSON serialization of the path specification."""
    parent_path_spec = os_path_spec.OSPathSpec(location='/tmp/test.7z')
    path_spec = seven_zip_path_spec.SevenZipPathSpec(
        location='/test', parent=parent_path_spec, stored_location='test',
        entry_index=1)

    serialized_path_spec = serializer.JsonPathSpecSerializer.WriteSerialized(
        path_spec)

    self.assertIsNotNone(serialized_path_spec)

    deserialized_path_spec = serializer.JsonPathSpecSerializer.ReadSerialized(
        serialized_path_spec)

    self.assertIsNotNone(deserialized_path_spec)
    self.assertEqual(deserialized_path_spec.location, '/test')
    self.assertEqual(deserialized_path_spec.stored_location, 'test')
    self.assertEqual(deserialized_path_spec.entry_index, 1)


if __name__ == '__main__':
  unittest.main()
