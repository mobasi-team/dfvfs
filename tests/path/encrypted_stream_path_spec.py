#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the encrypted stream path specification implementation."""

import unittest

from dfvfs.path import encrypted_stream_path_spec

from tests.path import test_lib


class EncryptedStreamPathSpecTest(test_lib.PathSpecTestCase):
  """Tests for the encrypted stream path specification implementation."""

  def testInitialize(self):
    """Tests the path specification initialization."""
    path_spec = encrypted_stream_path_spec.EncryptedStreamPathSpec(
        encryption_method='aes-xts', parent=self._path_spec)

    self.assertIsNotNone(path_spec)

    with self.assertRaises(ValueError):
      encrypted_stream_path_spec.EncryptedStreamPathSpec(
          encryption_method=None, parent=self._path_spec)

    with self.assertRaises(ValueError):
      encrypted_stream_path_spec.EncryptedStreamPathSpec(
          encryption_method='aes-xts', parent=None)

    with self.assertRaises(ValueError):
      encrypted_stream_path_spec.EncryptedStreamPathSpec(
          encryption_method='aes-xts', parent=self._path_spec, bogus='BOGUS')

  def testComparable(self):
    """Tests the comparable property."""
    path_spec = encrypted_stream_path_spec.EncryptedStreamPathSpec(
        cipher_mode='xts', encryption_method='aes-xts',
        initialization_vector=b'\x01\x02', key=b'\x03\x04',
        parent=self._path_spec)

    self.assertIsNotNone(path_spec)

    comparable = path_spec.comparable

    self.assertIn('type: TEST\n', comparable)
    self.assertIn('type: ENCRYPTED_STREAM', comparable)
    self.assertIn('cipher_mode: xts', comparable)
    self.assertIn('encryption_method: aes-xts', comparable)
    self.assertIn('initialization_vector: <redacted>', comparable)
    self.assertIn('key: <redacted>', comparable)
    self.assertNotIn('0102', comparable)
    self.assertNotIn('0304', comparable)


if __name__ == '__main__':
  unittest.main()
