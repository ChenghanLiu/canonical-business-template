"""Opt-in real MySQL round trip through the production reset method; no provider."""
import json
import os
from pathlib import Path
import unittest
import uuid

from factory.process import write_json
from factory.runner import ROOT
from factory.runtime import ComposeRuntime

LABELS = ['滨江充电中心', '已预约', '故障处理中', '设备维护通知', 'ASCII demo 123']
SESSION_SQL = ('SELECT JSON_OBJECT("client",@@character_set_client,"connection",@@character_set_connection,'
               '"results",@@character_set_results,"database",@@character_set_database,"server",@@character_set_server)')


@unittest.skipUnless(os.environ.get('FACTORY_V2_MYSQL_TEST') == '1',
                     'Set FACTORY_V2_MYSQL_TEST=1 for the owned real MySQL integration gate')
class MysqlResetTests(unittest.TestCase):
    def test_utf8_ascii_and_repeated_reset_round_trip_in_one_real_mysql(self):
        folder = ROOT / 'validation' / ('mysql-reset-' + uuid.uuid4().hex[:12])
        source = folder / 'source'
        (source / 'smoke').mkdir(parents=True)
        runtime = ComposeRuntime(source, folder / 'runtime')
        # MySQL-only controlled fixture. reset() and its real Compose/stdin path are
        # not mocked; the full application topology is exercised by customer runs.
        write_json(runtime.compose, {'services': {'mysql': {
            'image': 'mysql:8.4', 'pull_policy': 'never',
            'environment': {'MYSQL_ROOT_PASSWORD': 'fixture-root', 'MYSQL_DATABASE': 'fixture',
                            'MYSQL_USER': 'fixture', 'MYSQL_PASSWORD': 'fixture-password'},
            'volumes': ['database:/var/lib/mysql'],
            'healthcheck': {'test': ['CMD-SHELL', 'mysqladmin ping -h 127.0.0.1 --silent'],
                            'interval': '1s', 'timeout': '3s', 'retries': 90}}},
            'volumes': {'database': {}}})
        runtime.started = True
        self.addCleanup(runtime.stop)
        print('MYSQL_RESET_EVIDENCE=' + str(folder), flush=True)
        runtime.call('up', '-d', '--wait', '--wait-timeout', '90', 'mysql')
        container = runtime.call('ps', '-q', 'mysql')['stdout'].strip()
        self.assertTrue(container)

        def query(sql, explicit_charset=True):
            option = '--default-character-set=utf8mb4 ' if explicit_charset else ''
            return runtime.call('exec', '-T', 'mysql', 'sh', '-c',
                                'exec mysql ' + option + '--batch --raw --skip-column-names '
                                '--user="$MYSQL_USER" --password="$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "$1"',
                                'query', sql)['stdout'].strip()

        defaults = json.loads(query(SESSION_SQL, explicit_charset=False))
        # Observe default settings only; do not re-import broken Unicode data.
        client_defaults = runtime.call('exec', '-T', 'mysql', 'mysql', '--print-defaults')['stdout']
        help_text = runtime.call('exec', '-T', 'mysql', 'mysql', '--verbose', '--help')['stdout']
        locale = runtime.call('exec', '-T', 'mysql', 'sh', '-c',
                              'printf "LANG=%s\\nLC_ALL=%s\\nLC_CTYPE=%s\\n" "$LANG" "$LC_ALL" "$LC_CTYPE"')['stdout']
        write_json(folder / 'defaults.json', {'session': defaults, 'clientOptions': client_defaults,
                    'characterSetHelp': [line for line in help_text.splitlines() if 'default-character-set' in line],
                    'locale': locale})

        values = ','.join(f"({index},'{label}')" for index, label in enumerate(LABELS, 1))
        sql = ('CREATE TABLE IF NOT EXISTS reset_unicode_fixture (id int PRIMARY KEY, label varchar(128) NOT NULL) '
               'CHARACTER SET utf8mb4;\nSTART TRANSACTION;\nDELETE FROM reset_unicode_fixture;\n'
               f'INSERT INTO reset_unicode_fixture VALUES {values};\nCOMMIT;\n' + SESSION_SQL + ';\n')
        (source / 'smoke/reset.sql').write_text(sql, encoding='utf-8')
        resets = []
        for number in (1, 2):
            runtime.reset()
            receipt = json.loads((runtime.output / f'{runtime.count:03d}.json').read_text())
            session = json.loads(receipt['stdout'].strip().splitlines()[-1])
            self.assertEqual([session[k] for k in ('client', 'connection', 'results')], ['utf8mb4'] * 3)
            rows = [json.loads(line) for line in query(
                'SELECT JSON_OBJECT("id",id,"label",label,"hex",HEX(label)) '
                'FROM reset_unicode_fixture ORDER BY id').splitlines()]
            self.assertEqual([row['label'] for row in rows], LABELS)
            self.assertEqual([row['hex'] for row in rows], [label.encode('utf-8').hex().upper() for label in LABELS])
            collation = query('SELECT TABLE_COLLATION FROM information_schema.tables '
                              'WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME="reset_unicode_fixture"')
            self.assertTrue(collation.startswith('utf8mb4_'), collation)
            self.assertEqual(runtime.call('ps', '-q', 'mysql')['stdout'].strip(), container)
            resets.append({'reset': number, 'session': session, 'tableCollation': collation, 'rows': rows})
            if number == 1:
                query('UPDATE reset_unicode_fixture SET label="changed between resets" WHERE id=1')
        self.assertEqual(resets[0]['rows'], resets[1]['rows'])
        commands = [json.loads(p.read_text())['command'] for p in runtime.output.glob('[0-9]*.json')]
        self.assertEqual(sum('up' in command for command in commands), 1)
        write_json(folder / 'round-trip.json', {'ok': True, 'defaults': defaults, 'resets': resets,
                                               'container': container, 'runtimeStarts': 1, 'resetCount': 2})


if __name__ == '__main__':
    unittest.main()
