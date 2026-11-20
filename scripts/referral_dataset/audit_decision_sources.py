"""Audit who supplies candidate labels; do not infer clinical appropriateness."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys


def evidence_channel(record):
    kind = record.get('source_kind')
    role = record.get('speaker_role')
    if kind == 'consultation':
        if role == '医生':
            return '医生回答候选'
        return '问诊中的患者信息或其他发言'
    if kind == 'published_case':
        return '病例报告待定位医生决策'
    if kind == 'structured_ehr':
        return '结构化转运事件事实'
    return '其他来源单独保存'


def audit(database):
    source = database.resolve()
    channels = Counter()
    roles = Counter()
    doctor_kinds = Counter()
    doctor_status = Counter()
    question_roles = Counter()
    with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as conn:
        conn.execute('PRAGMA query_only=ON')
        for raw, status in conn.execute("SELECT json,event_status FROM records WHERE dataset_status='保留'"):
            record = json.loads(raw)
            channel = evidence_channel(record)
            channels[channel] += 1
            roles[record.get('speaker_role', '未知')] += 1
            if record.get('speaker_role') == '医生':
                doctor_kinds[record.get('source_kind', '未知')] += 1
            if channel == '医生回答候选':
                doctor_status[status] += 1
            if status == '患者询问':
                question_roles[record.get('speaker_role', '未知')] += 1
    with source.open('rb') as stream:
        sha = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {
        'dataset_version': '0.3.0',
        'database_sha256': sha,
        'policy': '以医生建议作为拟合标签依据；来源审核只是候选筛选，须另行核实内容与决策时点',
        'active_records': sum(channels.values()),
        'channels': dict(channels),
        'speaker_roles': dict(roles),
        'doctor_role_by_source_kind': dict(doctor_kinds),
        'consultation_doctor_by_event_status': dict(doctor_status),
        'patient_question_by_role': dict(question_roles),
        'frozen_records_modified': False,
        'clinical_labels_created': 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.database)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
