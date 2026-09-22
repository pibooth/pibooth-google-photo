"""Tests for uploads that outlive pibooth's processing state."""

import importlib
import logging
import os
import sys
import tempfile
import threading
import types
import unittest


# The upload queue can be tested without the camera and graphical dependencies.
pibooth = types.ModuleType('pibooth')
pibooth.hookimpl = lambda function: function
pibooth_utils = types.ModuleType('pibooth.utils')
pibooth_utils.LOGGER = logging.getLogger(__name__)
sys.modules.setdefault('pibooth', pibooth)
sys.modules.setdefault('pibooth.utils', pibooth_utils)
sys.modules.setdefault('requests', types.ModuleType('requests'))
plugin = importlib.import_module('pibooth_google_photo')


class Config(object):
    def get(self, section, key):
        return 'Pibooth'


class SlowPhotos(object):
    def __init__(self):
        self.started = threading.Event()
        self.release = threading.Event()
        self.second_started = threading.Event()
        self.release_second = threading.Event()
        self.uploads = []

    def upload(self, filename, album_name, data=None):
        if not self.uploads:
            self.started.set()
            self.release.wait(5)
        else:
            self.second_started.set()
            self.release_second.wait(5)
        self.uploads.append((os.path.basename(filename), album_name, data))
        return os.path.basename(filename)

    def get_temp_url(self, photo_id):
        return 'https://example.test/' + photo_id


class BackgroundUploadTests(unittest.TestCase):
    def test_processing_does_not_wait_and_keeps_each_picture(self):
        photos = SlowPhotos()
        app = types.SimpleNamespace(google_photos=photos,
                                    previous_picture_url='old')
        app.google_photos_uploader = plugin.GooglePhotosUploader(app)

        with tempfile.TemporaryDirectory() as directory:
            first = os.path.join(directory, 'first.jpg')
            second = os.path.join(directory, 'second.jpg')
            with open(first, 'wb') as output:
                output.write(b'first picture')
            with open(second, 'wb') as output:
                output.write(b'second picture')

            app.previous_picture_file = first
            plugin.state_processing_exit(app, Config())
            self.assertIsNone(app.previous_picture_url)
            self.assertTrue(photos.started.wait(2))

            app.previous_picture_file = second
            plugin.state_processing_exit(app, Config())
            os.remove(first)
            os.remove(second)
            self.assertIsNone(app.previous_picture_url)

            photos.release.set()
            self.assertTrue(photos.second_started.wait(2))
            self.assertIsNone(app.previous_picture_url)
            photos.release_second.set()
            app.google_photos_uploader.queue.join()

        self.assertEqual(photos.uploads, [
            ('first.jpg', 'Pibooth', b'first picture'),
            ('second.jpg', 'Pibooth', b'second picture'),
        ])
        self.assertEqual(app.previous_picture_url,
                         'https://example.test/second.jpg')


if __name__ == '__main__':
    unittest.main()
