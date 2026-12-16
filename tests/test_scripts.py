"""Black-box tests for every bundled skill script: run the CLI the way a skill tells Claude to.

Run: python3 -m unittest discover -s tests -v
Standard library only. Each test checks the exit code and the part of the output a user relies on.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


def script(rel):
    return SKILLS / rel


def run(path, *args, stdin=None, env=None, cwd=None):
    return subprocess.run(
        [sys.executable, str(path), *map(str, args)],
        input=stdin, capture_output=True, text=True, timeout=60,
        env={**os.environ, **(env or {})}, cwd=cwd,
    )


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path


class EveryScriptHasHelp(unittest.TestCase):
    """--help must print usage and exit 0, never a traceback."""

    def test_help(self):
        scripts = sorted(SKILLS.glob("*/*/scripts/*.py"))
        self.assertGreater(len(scripts), 0)
        for path in scripts:
            with self.subTest(script=path.relative_to(ROOT).as_posix()):
                result = run(path, "--help")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("usage:", result.stdout)
                self.assertNotIn("Traceback", result.stderr)


class LintMigration(TempDirTest):
    S = script("development/db-migration-safety/scripts/lint_migration.py")

    def test_flags_blocking_index_and_rename(self):
        result = run(self.S, "-", stdin=
                     "CREATE INDEX idx ON users(email);\n"
                     "ALTER TABLE users RENAME COLUMN a TO b;\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("index-not-concurrent", result.stdout)
        self.assertIn("breaking-rename", result.stdout)
        self.assertIn("no-lock-timeout", result.stdout)

    def test_safe_migration_passes(self):
        path = self.write("ok.sql", "SET lock_timeout = '2s';\n"
                                    "CREATE INDEX CONCURRENTLY idx ON users(email);\n")
        result = run(self.S, path)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("No risky patterns found", result.stdout)

    def test_concurrently_inside_transaction(self):
        result = run(self.S, stdin="BEGIN;\nCREATE INDEX CONCURRENTLY i ON t(c);\nCOMMIT;\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("concurrently-in-transaction", result.stdout)

    def test_missing_file_exits_2(self):
        result = run(self.S, self.tmp / "missing.sql")
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read", result.stderr)


class IamLint(TempDirTest):
    S = script("security-and-qa/iam-policy-review/scripts/iam_lint.py")

    def policy(self, *statements):
        return json.dumps({"Version": "2012-10-17", "Statement": list(statements)})

    def test_admin_policy_is_high(self):
        result = run(self.S, stdin=self.policy({"Effect": "Allow", "Action": "*", "Resource": "*"}))
        self.assertEqual(result.returncode, 1)
        self.assertIn("full administrator access", result.stdout)
        self.assertIn("iam:PassRole", result.stdout)

    def test_scoped_read_is_clean(self):
        path = self.write("p.json", self.policy(
            {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::bucket/*"}))
        result = run(self.S, path)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("No over-broad statements found", result.stdout)

    def test_public_principal_without_condition(self):
        result = run(self.S, stdin=self.policy(
            {"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
             "Resource": "arn:aws:s3:::bucket/*"}))
        self.assertEqual(result.returncode, 1)
        self.assertIn("public", result.stdout)

    def test_terraform_policy_string(self):
        doc = json.dumps({"policy": self.policy({"Effect": "Allow", "NotAction": "iam:*",
                                                 "Resource": "*"})})
        result = run(self.S, stdin=doc)
        self.assertEqual(result.returncode, 1)
        self.assertIn("NotAction", result.stdout)

    def test_bad_input_exits_2_not_1(self):
        # exit 1 means "HIGH finding"; input problems must be distinguishable.
        self.assertEqual(run(self.S, stdin="{not json").returncode, 2)
        self.assertEqual(run(self.S, stdin="{}").returncode, 2)
        self.assertEqual(run(self.S, self.tmp / "missing.json").returncode, 2)


class TestRegex(unittest.TestCase):
    S = script("development/regex-builder/scripts/test_regex.py")

    def test_all_cases_pass(self):
        result = run(self.S, r"^\d{5}(?:-\d{4})?$", "--match", "94103", "94103-1234",
                     "--no-match", "9410", "941031")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("4/4 cases pass", result.stdout)

    def test_failing_case_exits_1(self):
        result = run(self.S, r"^\d{4,5}$", "--match", "94103", "--no-match", "9410")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stdout)

    def test_warns_on_nested_quantifier(self):
        result = run(self.S, r"^(\w+\s?)*:", "--match", "ab:")
        self.assertIn("backtrack", result.stdout)


class ScanSecrets(TempDirTest):
    S = script("security-and-qa/secrets-precommit-check/scripts/scan_secrets.py")
    # Built at runtime so this file never contains a credential-shaped string.
    FAKE_AWS_KEY = "AKIA" + "QWERTYUIOPASDFGH"

    def test_finds_key_and_redacts_it(self):
        path = self.write("leak.py", f'aws_key = "{self.FAKE_AWS_KEY}"\n')
        result = run(self.S, "--files", path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("AWS access key ID", result.stdout)
        self.assertNotIn(self.FAKE_AWS_KEY, result.stdout + result.stderr)

    def test_allowlist_pragma(self):
        path = self.write("ok.py", f'k = "{self.FAKE_AWS_KEY}"  # pragma: allowlist secret\n')
        self.assertEqual(run(self.S, "--files", path).returncode, 0)

    def test_clean_file(self):
        path = self.write("clean.py", "x = 1\n")
        result = run(self.S, "--files", path)
        self.assertEqual(result.returncode, 0)
        self.assertIn("SAFE TO COMMIT", result.stdout)

    def test_scans_staged_changes(self):
        repo = self.tmp / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / "leak.py").write_text(f'k = "{self.FAKE_AWS_KEY}"\n', encoding="utf-8")
        subprocess.run(["git", "add", "leak.py"], cwd=repo, check=True)
        result = run(self.S, cwd=repo)
        self.assertEqual(result.returncode, 1)
        self.assertIn("leak.py:1", result.stdout)


class CheckHeaders(TempDirTest):
    S = script("security-and-qa/security-headers-check/scripts/check_headers.py")

    def test_missing_headers_are_high(self):
        path = self.write("h.txt", "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n"
                                   "Set-Cookie: sid=abc\r\n\r\n")
        result = run(self.S, "--headers-file", path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Strict-Transport-Security", result.stdout)
        self.assertIn("missing Secure, HttpOnly, SameSite", result.stdout)

    def test_hardened_headers_json(self):
        path = self.write("h.txt",
                          "HTTP/1.1 200 OK\r\n"
                          "Strict-Transport-Security: max-age=63072000; includeSubDomains\r\n"
                          "Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; "
                          "object-src 'none'; base-uri 'self'\r\n"
                          "X-Content-Type-Options: nosniff\r\n"
                          "Referrer-Policy: strict-origin-when-cross-origin\r\n"
                          "Permissions-Policy: camera=(), geolocation=()\r\n"
                          "Set-Cookie: sid=abc; Secure; HttpOnly; SameSite=Lax\r\n\r\n")
        result = run(self.S, "--headers-file", path, "--json")
        self.assertEqual(result.returncode, 0, result.stdout)
        findings = json.loads(result.stdout)["findings"]
        self.assertFalse([f for f in findings if f["severity"] in ("HIGH", "MEDIUM")], findings)


class AbTest(unittest.TestCase):
    S = script("data-and-analysis/ab-test-readout/scripts/ab_test.py")

    def test_significant_lift_matches_hand_calculation(self):
        # 5.00% vs 6.00% at n=10,000 each: unpooled SE = 0.322 pts -> CI +/-0.63 pts;
        # pooled z = 3.10 -> p = 0.0019.
        result = run(self.S, "--group", "control:10000:500", "--group", "variant:10000:600")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("+1.00 pts", result.stdout)
        self.assertIn("[+0.37, +1.63]", result.stdout)
        self.assertIn("p = 0.00192", result.stdout)
        self.assertIn("-> significant", result.stdout)
        self.assertIn("no sample ratio mismatch", result.stdout)

    def test_detects_sample_ratio_mismatch(self):
        result = run(self.S, "--group", "control:10000:500", "--group", "variant:12000:600")
        self.assertIn("SRM DETECTED", result.stdout)


class Retention(TempDirTest):
    S = script("data-and-analysis/cohort-retention-analysis/scripts/retention.py")

    def test_monthly_cohorts_blank_incomplete_periods(self):
        path = self.write("events.csv",
                          "user_id,ts\nu1,2026-01-05\nu2,2026-01-06\nu1,2026-02-03\n"
                          "u3,2026-02-10\nu2,2026-03-01\nu3,2026-03-02\nu1,2026-03-05\n")
        result = run(self.S, path, "--user-col", "user_id", "--time-col", "ts",
                     "--period", "month", "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = {r.split(",")[0]: r.split(",") for r in result.stdout.strip().splitlines()}
        # January cohort (u1, u2): u1 returns in February -> M1 = 50%.
        self.assertEqual(rows["2026-01-01"][1:4], ["2", "100.0%", "50.0%"])
        # March is not complete (data ends 2026-03-05), so M2 stays blank, not a fake drop.
        self.assertEqual(rows["2026-01-01"][4], "")
        self.assertEqual(rows["2026-02-01"][1:4], ["1", "100.0%", ""])


class ProfileCsv(TempDirTest):
    S = script("data-and-analysis/csv-data-summarizer/scripts/profile_csv.py")

    def test_types_missing_and_correlation(self):
        path = self.write("p.csv", "id,age,city,score\n1,34,NYC,1.5\n2,,SF,2.5\n"
                                   "3,29,NYC,3.0\n4,NA,LA,4.5\n5,41,NYC,5.0\n")
        result = run(self.S, path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("5 rows x 4 columns", result.stdout)
        self.assertIn("| age | int | 3 | 2 | 3 |", result.stdout)   # "" and "NA" are missing
        self.assertIn("| score | float |", result.stdout)
        self.assertIn("40.0% missing", result.stdout)
        self.assertIn("id ~ score: r = 0.99", result.stdout)

    def test_reads_pasted_data_from_stdin(self):
        result = run(self.S, "-", stdin="id;city\n1;NYC\n2;\n2;SF\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 rows x 2 columns (semicolon-separated)", result.stdout)
        self.assertIn("| city | text | 2 | 1 | 2 |", result.stdout)


class LogPatterns(TempDirTest):
    S = script("data-and-analysis/log-triage/scripts/log_patterns.py")
    LOG = ("2026-11-20T13:55:01 ERROR payment failed for user 123 order=abc-1 amount 50\n"
           "2026-11-20T13:55:02 ERROR payment failed for user 456 order=abc-2 amount 75\n"
           "2026-11-20T13:56:00 INFO request ok id=550e8400-e29b-41d4-a716-446655440000\n"
           "2026-11-20T13:57:00 ERROR payment failed for user 789 order=abc-3 amount 20\n")

    def test_groups_templates_and_hides_values(self):
        result = run(self.S, self.write("app.log", self.LOG))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Patterns: 2 from 4 lines", result.stdout)
        self.assertIn("| 1 | ERROR | 3 |", result.stdout)
        self.assertIn("<UUID>", result.stdout)
        self.assertNotIn("550e8400", result.stdout)
        self.assertNotIn("user 456", result.stdout)

    def test_level_filter_from_stdin(self):
        result = run(self.S, "-", "--level", "ERROR", stdin=self.LOG)
        self.assertIn("Patterns: 1 from 3 lines", result.stdout)
        self.assertNotIn("INFO request", result.stdout)


class Anonymize(TempDirTest):
    S = script("data-and-analysis/dataset-anonymizer/scripts/anonymize.py")

    def test_rules_applied_and_hash_is_stable(self):
        src = self.write("in.csv", "email,name,zip,age,notes,plan\n"
                                   "a@x.com,Ann,94103,37,call me at 415-555-1234,pro\n"
                                   "b@y.com,Bob,10001,52,ok,free\n"
                                   "a@x.com,Ann,94103,37,again,pro\n")
        rules = self.write("rules.json", json.dumps({
            "email": "hash", "name": "drop", "zip": "zip3", "age": "bucket:10",
            "notes": "redact"}))
        out = self.tmp / "out.csv"
        result = run(self.S, src, out, "--rules", rules, "--report",
                     env={"ANONYMIZE_KEY": "test-key"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("copied unchanged: plan", result.stdout)

        lines = out.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(lines[0], "email,zip,age,notes,plan")
        first, second, third = (line.split(",") for line in lines[1:])
        self.assertEqual(first[1:4], ["941**", "30-39", "call me at [phone]"])
        self.assertEqual(first[0], third[0])            # same input, same token
        self.assertNotEqual(first[0], second[0])
        text = out.read_text(encoding="utf-8")
        for secret in ("a@x.com", "Ann", "415-555-1234", "94103"):
            self.assertNotIn(secret, text)


if __name__ == "__main__":
    unittest.main()
