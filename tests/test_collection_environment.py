import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import collect_referral_sources as collection


class CollectionEnvironmentTests(unittest.TestCase):
    def test_specs_do_not_require_windows_temp_or_application_checkout(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            with patch.object(collection, 'BASE', base), patch.dict(os.environ, {}, clear=True):
                specs = collection.source_specs()
            local = [spec for spec in specs if 'local' in spec]
            self.assertEqual({spec['id'] for spec in local}, {'medchain', 'imcs21', 'pmc_patients'})
            for spec in local:
                for source, name in spec['local']:
                    self.assertTrue(Path(source).is_relative_to(base))
                    self.assertTrue(collection.LOCAL_URLS[spec['id']][name].startswith('https://'))
