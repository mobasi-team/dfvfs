#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the TAR path specification implementation."""

import unittest

from dfvfs.path import tar_path_spec

from tests.path import test_lib


class TARPathSpecTest(test_lib.PathSpecTestCase):
  """Tests for the TAR path specification implementation."""

  def testInitialize(self):
    """Tests the path specification initialization."""
    path_spec = tar_path_spec.TARPathSpec(
        location='/test', parent=self._path_spec, stored_location='test',
        entry_index=1)

    self.assertIsNotNone(path_spec)
    self.assertEqual(path_spec.entry_index, 1)
    self.assertEqual(path_spec.stored_location, 'test')

    with self.assertRaises(ValueError):
      tar_path_spec.TARPathSpec(location='/test', parent=None)

    with self.assertRaises(ValueError):
      tar_path_spec.TARPathSpec(location=None, parent=self._path_spec)

    with self.assertRaises(ValueError):
      tar_path_spec.TARPathSpec(
          location='/test', parent=self._path_spec, bogus='BOGUS')

  def testComparable(self):
    """Tests the path specification comparable property."""
    path_spec = tar_path_spec.TARPathSpec(
        location='/test', parent=self._path_spec, stored_location='test',
        entry_index=1)

    self.assertIsNotNone(path_spec)

    expected_comparable = '\n'.join([
        'type: TEST',
        'type: TAR, location: /test, stored_location: test, '
        'entry_index: 1',
        ''])

    self.assertEqual(path_spec.comparable, expected_comparable)

    other_path_spec = tar_path_spec.TARPathSpec(
        location='/test', parent=self._path_spec, stored_location='test',
        entry_index=2)

    self.assertNotEqual(path_spec.comparable, other_path_spec.comparable)


if __name__ == '__main__':
  unittest.main()
