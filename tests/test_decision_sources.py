import json
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from audit_decision_sources import audit, evidence_channel


class DecisionSourceTests(unittest.TestCase):
    def test_doctor_field_in_knowledge_is_not_clinical_advice(self):
        for kind in ('knowledge', 'synthetic', 'rewritten_consultation', 'mixed_qa'):
            with self.subTest(kind=kind):
                self.assertEqual(evidence_channel({'source_kind': kind, 'speaker_role': '医生'}), '其他来源单独保存')

    def test_patient_recount_stays_patient_context(self):
        self.assertEqual(evidence_channel({'source_kind': 'consultation', 'speaker_role': '患者', 'text_zh': '医生说让我转院'}), '问诊中的患者信息或其他发言')

    def test_doctor_response_is_candidate_not_final_label(self):
        self.assertEqual(evidence_channel({'source_kind': 'consultation', 'speaker_role': '医生'}), '医生回答候选')

    def test_documented_event_is_distinct_from_recommendation(self):
        self.assertEqual(evidence_channel({'source_kind': 'structured_ehr'}), '结构化转运事件事实')

    def test_audit_preserves_archive_and_counts_only_active(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'sample.sqlite'
            with closing(sqlite3.connect(path)) as conn:
                conn.execute('CREATE TABLE records(json TEXT,event_status TEXT,dataset_status TEXT)')
                record = json.dumps({'source_kind': 'consultation', 'speaker_role': '医生'})
                conn.executemany('INSERT INTO records VALUES(?,?,?)', [(record, '建议或计划', '保留'), (record, '建议或计划', '剔除')])
                conn.commit()
            before = path.read_bytes()
            result = audit(path)
            self.assertEqual(result['active_records'], 1)
            self.assertEqual(result['clinical_labels_created'], 0)
            self.assertEqual(path.read_bytes(), before)
