import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from scripts.editor_package import build


class EditorPackageTest(unittest.TestCase):
    def test_assets_and_entry_point(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'local.vsix'
            build(output)
            with ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                ElementTree.fromstring(archive.read('[Content_Types].xml'))
                manifest = ElementTree.fromstring(archive.read('extension.vsixmanifest'))
                for asset in manifest.iterfind('.//{*}Asset'):
                    self.assertIn(asset.attrib['Path'], archive.namelist())
                data = json.loads(archive.read('extension/package.json'))
                self.assertIn('extension/' + data['main'].removeprefix('./'), archive.namelist())
                self.assertEqual(manifest.find('.//{*}Identity').attrib['Version'], data['version'])
            with self.assertRaises(FileExistsError):
                build(output)
