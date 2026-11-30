"""No inference, builds or historical writes: source facts and runner doubles."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from factory.architecture import constraints, inspect_architecture, schema
from factory.runner import ROOT
import test_runner as runner_fixture

REQUIRED = '1. Use MyBatis-Plus, MySQL, Spring Boot, Vue and ElementUI with relational entities.'
POM = '''<project xmlns="http://maven.apache.org/POM/4.0.0"><dependencies>
<dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-spring-boot3-starter</artifactId></dependency>
<dependency><groupId>com.mysql</groupId><artifactId>mysql-connector-j</artifactId></dependency>
<dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>
</dependencies></project>'''
JAVA = '''import com.baomidou.mybatisplus.annotation.*;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
@TableName("orders") class Order { Long id, accountId; String name, metadata; }
interface OrderMapper extends BaseMapper<Order> {}
class OrderService { OrderMapper orders; void save(Order row) { orders.insert(row); } }
'''
SQL = 'create table orders(id bigint primary key, account_id bigint references accounts(id), name varchar(80), metadata json);'
BOOT = '''import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.SpringApplication;
@SpringBootApplication public class Application {
 public static void main(String[] args) { SpringApplication.run(Application.class, args); }
}'''
DOCUMENT_JAVA = '''import com.baomidou.mybatisplus.annotation.*;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.Map;
@TableName("everything") class Record { Long id; String kind,payload; }
interface RecordMapper extends BaseMapper<Record> {}
class Store { RecordMapper rows; ObjectMapper json;
 void save(String kind, Map<String,Object> data) {
  Record row=new Record();row.kind=kind;row.payload=json.writeValueAsString(data);rows.insert(row);
 }
}'''


def fixture(root, java=JAVA, sql=SQL, pom=POM):
    files = {'backend/pom.xml': pom, 'backend/src/main/java/Orders.java': java,
             'backend/src/main/java/Application.java': BOOT,
             'backend/src/main/resources/db/migration/V1__domain.sql': sql,
             'frontend/package.json': json.dumps({'dependencies': {'vue': '3', 'element-plus': '2'}}),
             'frontend/src/View.vue': '<script setup>import {ref} from "vue"</script><template><el-button>Save</el-button></template>'}
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return root


def check(report, name):
    return next(row for row in report['checks'] if row['check'] == name)


class ArchitectureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.source = fixture(Path(self.temp.name))

    def test_explicit_chinese_and_english_selections(self):
        chinese = '采用SpringBoot，依托MyBatis-Plus，数据库选用MySQL，前端采用Vue＋ElementUI。建立对应关系。'
        self.assertEqual(constraints(REQUIRED)['required'], constraints(chinese)['required'])
        self.assertEqual(len(constraints(REQUIRED)['required']), 6)

    def test_optional_negated_and_alternative_technologies_not_invented_as_requirements(self):
        for text in ('Use MySQL or PostgreSQL.', 'Do not use MyBatis-Plus.', 'May use Vue.', '建议使用MySQL'):
            self.assertFalse(constraints(text)['required'])
            self.assertTrue(constraints(text)['notVerified'])
        self.assertNotIn('relational', constraints('Do not require relational modeling.')['required'])

    def test_exclusion_of_other_technology_does_not_cancel_positive_selection(self):
        self.assertEqual(constraints('Use MyBatis-Plus, not JPA.')['required'], ['mybatis-plus'])
        self.assertEqual(constraints('使用MyBatis-Plus，不使用JPA。')['required'], ['mybatis-plus'])

    def test_required_dependencies_and_actual_mapper_entity_schema_links_pass(self):
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(check(report, 'mybatis-plus.usage')['evidence']['crudPaths'], ['backend/src/main/java/Orders.java'])
        self.assertEqual(check(report, 'mysql.dependency')['status'], 'PASS')

    def test_boot_dependency_without_bootstrap_is_not_verified(self):
        (self.source / 'backend/src/main/java/Application.java').unlink()
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(check(report, 'spring-boot.dependency')['status'], 'PASS')
        self.assertEqual(check(report, 'spring-boot.bootstrap')['status'], 'NOT VERIFIED')
        self.assertEqual(report['status'], 'NOT VERIFIED')
        self.assertTrue(report['ok'])

    def test_bootstrap_requires_real_imports_annotation_matching_application_and_main(self):
        path = self.source / 'backend/src/main/java/Application.java'
        for code in ('// ' + BOOT.replace('\n', '\n// '),
                     'class Note { String s=' + json.dumps(BOOT) + '; }',
                     BOOT.replace('SpringApplication.run(Application.class', 'SpringApplication.run(Other.class'),
                     BOOT.replace('public static void main', 'public static void preview'),
                     BOOT.replace('import org.springframework.boot.SpringApplication;', ''),
                     BOOT.replace('import org.springframework.boot.autoconfigure.SpringBootApplication;', '')):
            with self.subTest(code=code):
                path.write_text(code)
                self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'spring-boot.bootstrap')['status'], 'NOT VERIFIED')

    def test_supported_bootstrap_is_evidence_not_runtime_proof(self):
        boot = check(inspect_architecture(self.source, REQUIRED), 'spring-boot.bootstrap')
        self.assertEqual(boot['status'], 'PASS')
        self.assertEqual(boot['evidence']['paths'], ['backend/src/main/java/Application.java'])
        self.assertIn('not startup proof', boot['evidence']['scope'])

    def test_mybatis_only_does_not_substitute_for_plus(self):
        fixture(self.source, java='import org.apache.ibatis.annotations.Mapper; @Mapper interface Orders {}',
                pom=POM.replace('com.baomidou', 'org.mybatis.spring.boot').replace('mybatis-plus-spring-boot3-starter', 'mybatis-spring-boot-starter'))
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(check(report, 'mybatis-plus.dependency')['status'], 'FAIL')
        self.assertEqual(report['status'], 'FAIL')

    def test_jpa_substitution_without_plus_is_a_concrete_violation(self):
        fixture(self.source, java='import org.springframework.data.jpa.repository.JpaRepository; interface Orders extends JpaRepository<Order, Long> {}',
                pom=POM.replace('com.baomidou', 'org.springframework.boot').replace('mybatis-plus-spring-boot3-starter', 'spring-boot-starter-data-jpa'))
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(check(report, 'mybatis-plus.no-jpa-substitution')['status'], 'FAIL')
        self.assertEqual(report['status'], 'FAIL')

    def test_front_back_separation_assertion_is_not_silently_discharged(self):
        text = '系统采用前后端分离架构。后端使用SpringBoot，依托MyBatis-Plus；数据库采用MySQL。前端采用Vue与ElementUI。'
        report = inspect_architecture(self.source, text)
        self.assertEqual(report['status'], 'NOT VERIFIED')
        self.assertEqual(report['constraints']['notVerified'], ['系统采用前后端分离架构'])

    def test_jpa_source_without_plus_requirement_is_not_rejected_as_substitution(self):
        fixture(self.source, java='import jakarta.persistence.Entity; @Entity class JpaOrder {}')
        report = inspect_architecture(self.source, 'Use Spring Boot framework.\nUse Spring Data JPA persistence.')
        self.assertTrue(report['ok'])
        self.assertEqual(report['status'], 'NOT VERIFIED')
        self.assertNotIn('mybatis-plus.no-jpa-substitution', [c['check'] for c in report['checks']])

    def test_dependency_management_test_scope_and_comment_do_not_count(self):
        for pom in (POM.replace('<dependencies>', '<dependencyManagement><dependencies>').replace('</dependencies>', '</dependencies></dependencyManagement>'),
                    POM.replace('</artifactId>', '</artifactId><scope>test</scope>'),
                    '<project xmlns="http://maven.apache.org/POM/4.0.0"><!--' + POM + '--></project>'):
            (self.source / 'backend/pom.xml').write_text(pom)
            report = inspect_architecture(self.source, REQUIRED)
            self.assertEqual(check(report, 'mybatis-plus.dependency')['status'], 'FAIL')

    def test_declared_but_unused_framework_fails(self):
        (self.source / 'backend/src/main/java/Orders.java').write_text('class Orders {} // BaseMapper<Order>')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'mybatis-plus.usage')['status'], 'FAIL')

    def test_real_jpa_substitution_fails_but_dependency_alone_is_not_usage_proof(self):
        (self.source / 'backend/src/main/java/JpaOrders.java').write_text('import jakarta.persistence.Entity; @Entity class AlternateOrder {}')
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(check(report, 'mybatis-plus.no-jpa-substitution')['status'], 'FAIL')
        (self.source / 'backend/src/main/java/JpaOrders.java').unlink()
        (self.source / 'backend/pom.xml').write_text(POM.replace('</dependencies>', '<dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-data-jpa</artifactId></dependency></dependencies>'))
        self.assertTrue(inspect_architecture(self.source, REQUIRED)['ok'])

    def test_custom_unrecognized_usage_is_not_verified(self):
        (self.source / 'backend/src/main/java/Orders.java').write_text('import com.baomidou.mybatisplus.extension.service.IService; interface Orders extends IService<Order> {}')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'mybatis-plus.usage')['status'], 'NOT VERIFIED')

    def test_qualified_java_and_profile_scoped_maven_forms_are_not_guessed(self):
        (self.source / 'backend/src/main/java/Orders.java').write_text('interface Orders extends com.baomidou.mybatisplus.core.mapper.BaseMapper<Order> {}')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'mybatis-plus.usage')['status'], 'NOT VERIFIED')
        (self.source / 'backend/pom.xml').write_text(POM.replace('<dependencies>', '<profiles><profile><dependencies>').replace('</dependencies>', '</dependencies></profile></profiles>'))
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'mybatis-plus.dependency')['status'], 'NOT VERIFIED')

    def test_mapper_declaration_without_usage_is_not_proof(self):
        (self.source / 'backend/src/main/java/Orders.java').write_text(JAVA.split('class OrderService')[0])
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(check(report, 'mybatis-plus.usage')['status'], 'NOT VERIFIED')

    def test_generic_document_primary_storage_rejected_regardless_of_table_name(self):
        for column_type in ('json', 'longtext'):
            fixture(self.source, DOCUMENT_JAVA,
                    f'create table everything(id bigint primary key,kind varchar(80),payload {column_type});')
            report = inspect_architecture(self.source, REQUIRED)
            self.assertFalse(report['ok'])
            self.assertEqual(check(report, 'relational.domain-storage')['evidence']['genericMappedTables'], ['everything'])

    def test_minimal_json_metadata_shape_without_whole_document_write_not_falsely_rejected(self):
        fixture(self.source, sql='create table orders(id bigint,kind varchar(40),payload json);')
        report = inspect_architecture(self.source, REQUIRED)
        self.assertTrue(report['ok'])
        self.assertEqual(check(report, 'relational.domain-storage')['status'], 'NOT VERIFIED')

    def test_generic_eav_primary_storage_rejected(self):
        fixture(self.source, sql='create table orders(id bigint,entity_id bigint,attribute_key varchar(80),value varchar(255));')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'relational.domain-storage')['status'], 'FAIL')

    def test_legitimate_json_metadata_not_rejected(self):
        report = inspect_architecture(self.source, REQUIRED)
        self.assertTrue(report['ok'])
        self.assertFalse(check(report, 'relational.domain-storage')['evidence']['genericMappedTables'])

    def test_comments_and_strings_do_not_create_usage_or_fake_relations(self):
        fixture(self.source, JAVA.split('class OrderService')[0] + '\n// orders.insert(row);\nclass Notes { String s="orders.insert(row);"; }',
                'create table orders(id bigint,name varchar(80),metadata json); -- FOREIGN KEY(id) REFERENCES orders(id)')
        report = inspect_architecture(self.source, REQUIRED)
        self.assertEqual(check(report, 'mybatis-plus.usage')['status'], 'NOT VERIFIED')
        self.assertEqual(check(report, 'relational.relationships')['status'], 'NOT VERIFIED')

    def test_quoted_crud_and_imports_are_not_executable_source(self):
        fixture(self.source, JAVA.replace('orders.insert(row);', 'String hint="orders.insert(row);";'))
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'mybatis-plus.usage')['status'], 'NOT VERIFIED')
        fixture(self.source, 'class Note { String hint="import com.baomidou.mybatisplus.core.mapper.BaseMapper;"; }')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'mybatis-plus.usage')['status'], 'FAIL')

    def test_additive_domain_schema_changes_are_not_guessed(self):
        (self.source / 'backend/src/main/resources/db/migration/V2__changes.sql').write_text('alter table orders add column notes varchar(255);')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'relational.domain-storage')['status'], 'NOT VERIFIED')

    def test_component_string_examples_do_not_prove_element_ui_usage(self):
        (self.source / 'frontend/src/View.vue').write_text('<script setup>const text="<el-button>"</script><template><div>Read</div></template>')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'element-ui.compatible-components')['status'], 'FAIL')

    def test_migration_drops_and_quoted_commas_are_respected(self):
        extra = self.source / 'backend/src/main/resources/db/migration/V2__changes.sql'
        extra.write_text('create table retired(id bigint,kind varchar(40),payload json); drop table retired;')
        tables, _ = schema(self.source)
        self.assertNotIn('retired', tables)
        self.assertEqual(set(tables['orders']['columns']), {'id', 'account_id', 'name', 'metadata'})

    def test_unsupported_domain_schema_changes_remain_not_verified(self):
        (self.source / 'backend/src/main/resources/db/migration/V2__changes.sql').write_text('alter table orders drop column name;')
        self.assertEqual(check(inspect_architecture(self.source, REQUIRED), 'relational.domain-storage')['status'], 'NOT VERIFIED')

    def test_unsupported_architectural_assertions_not_verified(self):
        report = inspect_architecture(self.source, REQUIRED + '\nRequire Kubernetes microservices and 3NF.')
        self.assertEqual(report['status'], 'NOT VERIFIED')
        self.assertTrue(report['ok'])
        self.assertTrue(check(report, 'unsupported-or-ambiguous-assertion')['evidence'])

    def test_unrecognized_framework_selection_not_silently_verified(self):
        report = inspect_architecture(self.source, '1. Backend must use Quarkus framework.')
        self.assertEqual(report['status'], 'NOT VERIFIED')
        self.assertTrue(check(report, 'unsupported-or-ambiguous-assertion')['evidence'])

    def test_no_constraints_keeps_existing_starter_valid(self):
        self.assertEqual(inspect_architecture(ROOT / 'starter', '1. Sign in')['checks'], [])

    def test_mysql_resolved_config_matches_or_explicitly_rejects_substitution(self):
        def config(image='mysql:8.4', url='jdbc:mysql://mysql:3306/demo'):
            return {'services': {'mysql': {'image': image}, 'backend': {'environment': {'SPRING_DATASOURCE_URL': url}}}}
        for value, status in ((config(), 'PASS'), (config(url='jdbc:h2:mem:demo'), 'FAIL'),
                              (config(image='postgres:17'), 'FAIL'), (config(image='custom/database:1'), 'NOT VERIFIED'),
                              (config(url=None), 'NOT VERIFIED')):
            report = inspect_architecture(self.source, REQUIRED, value)
            self.assertEqual(check(report, 'mysql.runtime-configuration')['status'], status)

    def test_historical_original_and_repaired_sources_distinguished_without_writes(self):
        raw = (ROOT / 'runs/textbook-circulation-full-20261009112716Z-4141d7b0/pipeline/requirements.md').read_text()
        sources = [ROOT / 'runs/textbook-circulation-full-20261009112716Z-4141d7b0/pipeline/source',
                   ROOT / 'runs/textbook-circulation-critical-repair-20261009T123013Z/source']
        for source, expected in zip(sources, ('FAIL', 'PASS')):
            paths = list((source / 'backend/src').rglob('*')) + [source / 'backend/pom.xml', source / 'frontend/package.json']
            before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()}
            report = inspect_architecture(source, raw)
            if expected == 'FAIL':
                self.assertEqual(report['status'], expected)
            else:
                self.assertTrue(report['ok'])
                supported = [c for c in report['checks'] if c['check'] != 'unsupported-or-ambiguous-assertion']
                self.assertTrue(supported)
                self.assertTrue(all(c['status'] == 'PASS' for c in supported))
            self.assertEqual(before, {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in before})

    def test_production_has_no_customer_schema_names_or_table_count(self):
        text = (ROOT / 'factory/architecture.py').read_text()
        for value in ('textbook', 'book_requests', 'circulation_events', 'domain_records', '26 tables', '21 business'):
            self.assertNotIn(value, text)


class ArchitectureRunnerTests(unittest.TestCase):
    setUp = runner_fixture.RunnerTests.setUp
    execute = runner_fixture.RunnerTests.execute

    def test_not_verified_architecture_propagates_without_becoming_architecture_pass(self):
        unknown = {'ok': True, 'status': 'NOT VERIFIED', 'constraints': {}, 'checks': [
            {'check': 'unsupported-or-ambiguous-assertion', 'status': 'NOT VERIFIED', 'evidence': 'Unsupported architecture assertion'}]}
        with patch('factory.runner.inspect_architecture', return_value=unknown):
            result = self.execute()
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(result['architecture'], unknown)
        self.assertEqual(json.loads((self.folder / 'run/architecture.json').read_text()), unknown)

    def test_architecture_failure_stops_before_build_runtime_and_never_full_pass(self):
        failure = {'ok': False, 'status': 'FAIL', 'constraints': {}, 'checks': []}
        with patch('factory.runner.inspect_architecture', return_value=failure):
            result = self.execute()
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual((self.engineering.builds, self.runtime.starts), (0, 0))
        self.assertIn('Architecture fidelity failed', result['error'])
        self.assertEqual(json.loads((self.folder / 'run/architecture.json').read_text()), failure)

    def test_same_existing_customer_repair_budget_and_real_rebuild_path(self):
        failure = {'ok': False, 'status': 'FAIL', 'constraints': {}, 'checks': []}
        passed = dict(failure, ok=True, status='PASS')
        fixer = runner_fixture.Fixer()
        with patch('factory.runner.inspect_architecture', side_effect=[failure, passed]) as inspect:
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('PASS', 1, 1))
        self.assertEqual((inspect.call_count, self.engineering.builds, self.runtime.starts), (2, 1, 1))

    def test_persistent_architecture_failure_never_weakens_functional_floor_or_budget(self):
        failure = {'ok': False, 'status': 'FAIL', 'constraints': {}, 'checks': []}
        fixer = runner_fixture.Fixer()
        with patch('factory.runner.inspect_architecture', return_value=failure):
            result = self.execute(fixer=fixer)
        self.assertEqual((result['status'], result['repairRounds'], fixer.calls), ('FAIL', 2, 2))
        self.assertEqual((self.engineering.builds, self.runtime.starts), (0, 0))

    def test_existing_source_is_checked_without_generation(self):
        failure = {'ok': False, 'status': 'FAIL', 'constraints': {}, 'checks': []}
        with patch('factory.runner.inspect_architecture', return_value=failure):
            result = self.execute(existing_source=ROOT / 'starter')
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(result['provider'], [])
        self.assertEqual(self.runtime.starts, 0)

    def test_runtime_architecture_failure_is_preserved_and_owned_runtime_cleaned(self):
        failure = {'ok': False, 'status': 'FAIL', 'constraints': {}, 'checks': []}
        passed = dict(failure, ok=True, status='PASS')
        self.runtime.compose = self.folder / 'compose.json'
        self.runtime.compose.write_text('{"services":{}}')
        with patch('factory.runner.inspect_architecture', side_effect=[passed, failure]) as inspect:
            result = self.execute()
        self.assertEqual((result['status'], self.runtime.starts, self.runtime.stops), ('FAIL', 1, 1))
        self.assertEqual(inspect.call_args.args[2], {'services': {}})


class QualityContractTests(unittest.TestCase):
    def test_concise_high_priority_architecture_identity_logo_ux_and_media_contract(self):
        prompt = (ROOT / 'prompts/builder.md').read_text()
        contract = prompt.split('BUILDER QUALITY CONTRACT')[1].split('Inspect the existing starter')[0]
        self.assertLess(len(contract.splitlines()), 45)
        for value in ('MyBatis-Plus', 'generic JSON-record/EAV', 'typed entities', 'not merely dependencies',
                      'current work over secondary history', 'natural', 'arbitrary equal heights',
                      'Status labels', 'observable effects', 'meaningful labels', 'readable domain metadata',
                      'related workflow steps', 'Clear stale detail/actions', 'official system name exactly',
                      'neutral descriptive name', 'No invented nicknames', 'clean text wordmark', 'generic circular',
                      'No AI-generated logos', 'honest no-image fallbacks', 'BUSINESS MEDIA',
                      'PRESENTATION MEDIA', 'Actual uploads take precedence'):
            self.assertIn(value, contract)
        self.assertLess(prompt.index('BUILDER QUALITY CONTRACT'), prompt.index('VISUAL-FIRST BUILDER CONTRACT'))
        self.assertNotIn('校园闲置教材循环平台', prompt)

    def test_visual_first_floor_optional_stages_and_provider_roles_remain(self):
        prompt = (ROOT / 'prompts/builder.md').read_text()
        for value in ('VISUAL-FIRST BUILDER CONTRACT', 'FUNCTIONAL FLOOR', 'operation(info, req, op',
                      'Media Slot Completion', 'SAME initial Builder invocation', 'No extra UI planning/provider call'):
            self.assertIn(value, prompt)
        runner = (ROOT / 'factory/runner.py').read_text()
        self.assertIn('repair_limit=2', runner)
        self.assertIn('finish_product(', runner)
        agents = (ROOT / 'factory/codex_agents.py').read_text()
        for role in ('builder', 'fixer', 'finisher'):
            self.assertEqual(agents.count("self.provider.invoke('" + role + "'"), 1)
        for name in ('ux-agent.md', 'visual-critic.md', 'ui-planner.md', 'media-agent.md'):
            self.assertFalse((ROOT / 'prompts' / name).exists())


if __name__ == '__main__':
    unittest.main()
