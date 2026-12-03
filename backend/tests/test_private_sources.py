import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from backend.agent import run
from backend.core import apply_document_links

ROOT = Path(__file__).resolve().parents[2]

class PrivateSourceTests(unittest.TestCase):
    def test_private_source_has_provenance_but_is_not_exported(self):
        registry = json.loads((ROOT / 'documents/documents.json').read_text())
        private = next(d for d in registry['documents'] if d.get('kind') == 'supplied_private')
        registry['documents'] = [private]
        plans = json.loads((ROOT / 'plans/plans.json').read_text())
        self.assertEqual(apply_document_links(copy.deepcopy(plans), registry), [])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, data in [('documents/documents.json', registry), ('documents/baseline.json', {'documents': {}}), ('plans/plans.json', plans), ('attestations/attestations.json', {'tracks': {}})]:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(data))
            with patch('backend.agent.fetch_document_text', side_effect=AssertionError('Private source exported')):
                self.assertEqual(run(dry_run=True, offline_dir=directory, root=root, env={})['changed'], [])
