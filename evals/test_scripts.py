"""Behavior tests of the skill scripts. Run: python3 -m unittest discover -s evals -p 'test_*.py'"""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "qa"))
from testcase_table import rows as table_rows  # noqa: E402

LIBS = all(importlib.util.find_spec(name) for name in ("openpyxl", "docx", "pdfplumber", "xlrd", "fpdf"))
WITH = "run with: uv run --with openpyxl --with python-docx --with pdfplumber --with xlrd --with fpdf2"


def run(skill, script, *args, cwd=None, env=None):
    folder = ROOT / "skills" / skill / "scripts" if skill else ROOT / "tools" / "qa"
    return subprocess.run([sys.executable, "-B", str(folder / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd, env={**os.environ, **(env or {})})


CASES = """| ID | Title | Priority | Layer | Preconditions and data | Steps | Expected result | Status |
|---|---|---|---|---|---|---|---|
| TC-LOGIN-001 | Đăng nhập đúng | high | api | user | 1. Gọi API | HTTP 200 và có id | new |
| TC-LOGIN-002 | Sai mật khẩu | medium | ui | user | 1. Nhập sai<br>2. Bấm | Hiện "sai mật khẩu" | automated |
| TC-LOGIN-003 | Mở khoá | low | manual | | | unknown | blocked: Q1 |
"""


class TestScripts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_detect_reports_stack_and_never_env_values(self):
        self.put("requirements.txt", "pytest\npsycopg\n")
        self.put("tests/test_a.py", "")
        self.put(".env.example", "DATABASE_URL=postgres://u:hunter2@h/db\n")
        self.put(".env", "SECRET=topsecret\n")
        out = run("qa-setup-project", "detect_project.py", self.dir).stdout
        found = json.loads(out)
        self.assertEqual(found["languages"], ["python"])
        self.assertEqual(found["test_tools"], ["pytest"])
        self.assertEqual(found["databases"], ["postgres"])
        self.assertEqual(found["env_names"], ["DATABASE_URL"])
        self.assertNotIn("hunter2", out)
        self.assertNotIn("topsecret", out)

    def test_init_is_idempotent_and_honors_custom_folder(self):
        for _ in range(2):
            self.assertEqual(run("qa-setup-project", "init_workspace.py", "login", "--root", self.dir,
                                 "--qa-folder", "quality").returncode, 0)
            knowledge = self.dir / "quality/shared/knowledge.md"
            if _ == 0:
                knowledge.write_text("kept", encoding="utf-8")
        self.assertEqual(knowledge.read_text(encoding="utf-8"), "kept")
        rules = (self.dir / ".gitignore").read_text().splitlines()
        self.assertEqual(rules.count("quality/shared/reports/"), 1)
        self.assertTrue((self.dir / "quality/features/login/1-input").is_dir())
        self.assertIn("QA folder: quality/", (self.dir / "qa/profile.md").read_text())
        self.assertNotEqual(run("qa-setup-project", "init_workspace.py", "../x", "--root", self.dir).returncode, 0)
        self.assertNotEqual(run("qa-setup-project", "init_workspace.py", "a", "--root", self.dir,
                                "--qa-folder", "../out").returncode, 0)

    def test_old_and_new_case_columns_are_both_accepted(self):
        old = self.put("old.md", "| ID | Title | Priority | Layer | Preconditions and data | Steps | Expected result | Status |\n"
                                 "|---|---|---|---|---|---|---|---|\n| TC-A-001 | t | high | api | | 1. go | HTTP 200 | new |\n")
        self.assertEqual(run("qa-write-test-cases", "check_testcases.py", old).returncode, 0)
        source = self.put("sheet.csv", "Requirement ID,Test type,Title,Steps,Expected result\nR7,security,t,go,HTTP 403\n")
        target = self.dir / "testcases.md"
        out = run("qa-write-test-cases", "import_testcases.py", source, "--out", target, "--feature", "A")
        self.assertEqual(out.returncode, 0, out.stderr)
        text = target.read_text(encoding="utf-8")
        self.assertIn("| ID | Title | Requirement | Type |", text)
        self.assertIn("| R7 | security |", text)

    def test_traceability_matrix(self):
        feature = self.dir / "qa/features/login"
        self.put("qa/features/login/2-process/analysis.md",
                 "| Rule | Description | Source |\n|---|---|---|\n| R1 | Password length | spec |\n| R2 | Lock | spec |\n| R3 | Unlock | spec |\n")
        self.put("qa/features/login/2-process/testcases.md",
                 "| ID | Title | Requirement | Steps | Expected result | Status |\n|---|---|---|---|---|---|\n"
                 "| TC-LOGIN-001 | a | R1 | s | e | pass (2026-01-01) |\n| TC-LOGIN-002 | b | R1, R2 | s | e | fail (2026-01-01) |\n")
        self.put("qa/features/login/3-output/bugs/lock.md", "- Test case / spec: TC-LOGIN-002\n")
        target = feature / "3-output/reports/traceability.md"
        out = run("qa-run-and-report-tests", "trace_coverage.py", feature, "--matrix", target)
        self.assertTrue(target.is_file(), out.stderr)
        text = target.read_text(encoding="utf-8")
        self.assertIn("| R1 | Password length | TC-LOGIN-001, TC-LOGIN-002 | fail | lock.md |", text)
        self.assertIn("| R3 | Unlock | none | no case | none |", text)
        self.assertIn("at least one case: 2/3", text)
        self.assertIn("all cases passed: 0/3", text)

    def test_setup_without_feature_then_check_reports_gaps(self):
        self.put("App.csproj", '<PackageReference Include="xunit" />')
        self.put(".github/workflows/ci.yml", "on: push")
        self.put("docs/login testcases.xlsx", "")
        self.put(".env.example", "JIRA_URL=\ndb=")
        self.put("docker-compose.yml", "image: mariadb")
        found = json.loads(run("qa-setup-project", "detect_project.py", self.dir).stdout)
        self.assertEqual((found["languages"], found["test_tools"], found["databases"], found["trackers"]),
                         (["csharp"], ["xunit"], ["mariadb"], ["jira"]))
        self.assertEqual((found["ci_files"], found["case_files"]),
                         ([".github/workflows/ci.yml"], ["docs/login testcases.xlsx"]))
        self.assertEqual(run("qa-setup-project", "init_workspace.py", "--root", self.dir).returncode, 0)
        self.assertFalse((self.dir / "qa" / "features").exists())
        self.put("qa/templates/bug-report.md", "<!-- qa-skills bug-report 1.0.0 -->\n# title\n")
        self.put("qa/templates/nonsense.md", "x")
        out = run("qa-setup-project", "check_setup.py", self.dir)
        self.assertEqual(out.returncode, 1)
        for part in ("'Bug tracker' is not filled", "keep '- Severity:'", "copied from 1.0.0", "nonsense.md: no built-in"):
            self.assertIn(part, out.stdout)

    def test_setup_check_accepts_real_answers_and_unmodified_templates(self):
        self.put("requirements.txt", "pytest\npsycopg\npymongo\n")
        self.assertEqual(run("qa-setup-project", "init_workspace.py", "--root", self.dir).returncode, 0)
        profile = self.dir / "qa" / "profile.md"
        answers = {"App types": "web, api", "Database type": "postgres, mongodb", "Test framework": "unknown",
                   "Test types": "smoke | regression"}
        lines = profile.read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines):
            if line.startswith("- "):
                name = line[2:].split(":")[0]
                lines[i] = f"- {name}: {answers.get(name, 'qa/' if name == 'QA folder' else 'unknown')}"
        profile.write_text("\n".join(lines), encoding="utf-8")
        for name in ("testcases.md", "analysis.md", "execution-log.md", "bug-report.md"):
            source = next(ROOT.glob(f"skills/*/assets/{name}"))
            self.put(f"qa/templates/{name}", source.read_text(encoding="utf-8"))
        out = run("qa-setup-project", "check_setup.py", self.dir)
        self.assertEqual((out.returncode, out.stdout.strip()), (0, "ok: profile and templates are current"))

    def test_testcase_table_keeps_bad_ids_and_refuses_extra_cells(self):
        typo = self.put("t.md", CASES + "| TC_LOGIN_004 | x | low | api | | 1. x | HTTP 200 | new |\n")
        result = run("qa-write-test-cases", "check_testcases.py", typo)
        self.assertEqual(result.returncode, 1)
        self.assertIn("TC_LOGIN_004", result.stdout)
        pipe = self.put("p.md", CASES + "| TC-LOGIN-004 | x | low | api | | a | b | HTTP 200 | new |\n")
        out = self.dir / "out.csv"
        result = run("qa-write-test-cases", "export_testcases.py", pipe, "--out", out)
        self.assertEqual(result.returncode, 1)
        self.assertIn("too many cells", result.stderr)
        self.assertFalse(out.exists())

    def test_check_testcases(self):
        good = self.put("c.md", CASES)
        self.assertEqual(run("qa-write-test-cases", "check_testcases.py", good).returncode, 0)
        bad = self.put("b.md", CASES + "| TC-LOGIN-001 | x | urgent | api | | 1. | It works | done |\n")
        result = run("qa-write-test-cases", "check_testcases.py", bad)
        self.assertEqual(result.returncode, 1)
        for text in ("duplicate ID", "Priority", "unknown status", "empty Steps", "not observable"):
            self.assertIn(text, result.stdout)

    def test_export_csv_keeps_vietnamese_and_blocks_formulas(self):
        source = self.put("c.md", CASES.replace("Đăng nhập đúng", "=1+1 Đăng nhập"))
        out = self.dir / "c.csv"
        self.assertEqual(run("qa-write-test-cases", "export_testcases.py", source, "--out", out).returncode, 0)
        text = out.read_text(encoding="utf-8-sig")
        self.assertIn("'=1+1 Đăng nhập", text)
        self.assertIn("1. Nhập sai\n2. Bấm", text)

    def test_scan_automation(self):
        self.put("qa/features/login/2-process/testcases.md", CASES)
        found = json.loads(run("qa-learn-automation", "scan_automation.py", self.dir / "qa").stdout)
        self.assertEqual(found["features"]["login"], {"total": 3, "automated": 1, "manual_only": 1})
        self.assertEqual([c["id"] for c in found["next_candidates"]], ["TC-LOGIN-001"])

    def test_mask_evidence(self):
        secret = ('{"password": "p@ss w0rd", "name": "Hương"}\nAuthorization: Bearer abcdefghijklmnop\n'
                  'GET /x?access_token=zzz999&page=2\npostgres://u:hunter2@db/x\nmail huong@example.com 0912345678\n'
                  '{"name": "Cookie", "value": "sid=1234567"}\n')
        source = self.put("log.txt", secret)
        self.assertEqual(run(None, "mask_evidence.py", source, "--out-dir", self.dir / "out").returncode, 0)
        text = (self.dir / "out/log.txt").read_text(encoding="utf-8")
        for leaked in ("p@ss", "abcdefghijklmnop", "zzz999", "hunter2", "huong@", "0912345678", "1234567"):
            self.assertNotIn(leaked, text)
        self.assertIn("Hương", text)
        self.assertIn("page=2", text)
        self.assertEqual(source.read_text(encoding="utf-8"), secret)
        self.assertNotEqual(run(None, "mask_evidence.py", source, "--out-dir", self.dir).returncode, 0)

    def test_test_data_boundaries(self):
        data = json.loads(run("qa-test-api-database", "make_test_data.py", "text", "--min", 8, "--max", 64).stdout)
        lengths = {len(d["value"]): d["valid"] for d in data if d["case"].startswith("length")}
        self.assertEqual(lengths, {7: False, 8: True, 9: True, 63: True, 64: True, 65: False})

    def test_api_check(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                self.send_response(201 if body["password"] == "s3cret-pass" else 400)
                self.end_headers()
                self.wfile.write(json.dumps({"id": 7, "token": "tok-123456", "who": body.get("who")}).encode())

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            request = {"method": "POST", "path": "/u", "body": {"password": "${PW}", "who": "${unique}"}}
            checks = self.put("a.json", json.dumps([
                {"id": "ok", "request": request, "expect": {"status": 201, "fields": {"id": 7}}, "save": {"uid": "id"}},
                {"id": "bad", "request": request, "expect": {"status": 200, "fields": {"nope": 1}}}]))
            out = self.dir / "t.json"
            result = run("qa-test-api-database", "api_check.py", checks, "--base-url-env", "BASE", "--out", out,
                         env={"BASE": f"http://127.0.0.1:{server.server_port}", "PW": "s3cret-pass"})
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("PASS ok", result.stdout)
        self.assertIn("status 201, expected 200", result.stdout)
        saved = out.read_text(encoding="utf-8")
        self.assertNotIn("s3cret-pass", saved)
        self.assertNotIn("tok-123456", saved)

    def test_api_check_reports_redirects_and_never_follows_them(self):
        hits = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                hits.append(self.path)
                self.send_response(302 if self.path == "/old" else 200)
                self.send_header("Location", "/new")
                self.end_headers()

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            checks = self.put("r.json", json.dumps([{
                "id": "moved", "request": {"path": "/old", "headers": {"Authorization": "Bearer x"}},
                "expect": {"status": 302}}]))
            result = run("qa-test-api-database", "api_check.py", checks, "--base-url-env", "BASE",
                         env={"BASE": f"http://127.0.0.1:{server.server_port}"})
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(hits, ["/old"])

    def test_loop_import_run_status_report(self):
        source = self.put("old.csv", "Mã TC,Tên,Độ ưu tiên,Layer,Các bước,Kết quả mong đợi,Module\n"
                          "1,Đăng nhập,Cao,api,Gọi API,HTTP 200,Auth\n,,,,Đọc token,Có token,\n"
                          "2,'=SUM lỗi,Thấp,ui,a | b,Hiện lỗi,Auth\n")
        feature = self.dir / "qa/features/login"
        cases = feature / "2-process/testcases.md"
        result = run("qa-write-test-cases", "import_testcases.py", source, "--out", cases, "--feature", "LOGIN")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("extra column: Module", result.stdout)
        self.assertIn("1. Gọi API".split(". ")[1] + "<br>Đọc token", cases.read_text(encoding="utf-8"))
        self.assertEqual(run("qa-write-test-cases", "check_testcases.py", cases).returncode, 0)

        self.put("r.xml", '<testsuite><testcase name="TC-LOGIN-001 ok"/><testcase name="test_TC_LOGIN_002">'
                 '<failure message="x"/></testcase><testcase name="TC-LOGIN-009 gone"/></testsuite>')
        before = cases.read_text(encoding="utf-8")
        result = run("qa-run-and-report-tests", "update_status.py", cases, "--junit", self.dir / "r.xml",
                     "--date", "2030-01-02")
        self.assertIn("results without a test case: TC-LOGIN-009", result.stdout, result.stderr)
        after = cases.read_text(encoding="utf-8")
        self.assertEqual(after, before.replace("| new |", "| automated (pass 2030-01-02) |", 1)
                         .replace("| new |", "| automated (fail 2030-01-02) |", 1))
        self.assertEqual(run("qa-write-test-cases", "check_testcases.py", cases).returncode, 0)

        self.put("qa/features/login/3-output/reports/2030-01-02-execution.md",
                 "| Case | Result (pass, fail) |\n|---|---|\n| TC-LOGIN-001 | pass |\n")
        self.put("qa/features/login/3-output/bugs/2030-01-02-x.md", "- Severity: major\n")
        out = run("qa-run-and-report-tests", "report_stats.py", self.dir / "qa", "--date", "2030-01-02")
        found = json.loads(out.stdout)["features"]["login"]
        self.assertEqual(found["status"], {"pass": 1, "fail": 1, "flaky": 0, "blocked": 0, "not run": 0})
        self.assertEqual((found["total"], found["automated"]), (2, 2))
        self.assertEqual(found["run_on_date"], {"pass": 1, "fail": 1})
        self.assertEqual(found["bugs"][0]["severity"], "major")

        self.put("qa/features/login/2-process/analysis.md", "| Rule | Description | Source |\n|---|---|---|\n"
                 "| R1 | a | s |\n| R2 | b | s |\n\n| Rule | Cases |\n|---|---|\n| R1 | TC-LOGIN-001 |\n")
        result = run("qa-run-and-report-tests", "trace_coverage.py", feature)
        self.assertEqual(json.loads(result.stdout)["rules_without_case"], ["R2"], result.stderr)
        self.assertEqual(result.returncode, 1)

        out = self.dir / "out.csv"
        self.assertEqual(run("qa-write-test-cases", "export_testcases.py", cases, "--out", out).returncode, 0)
        back = self.dir / "back.md"
        self.assertEqual(run("qa-write-test-cases", "import_testcases.py", out, "--out", back).returncode, 0)
        self.assertEqual(list(table_rows(back)), list(table_rows(cases)))

    def test_manual_and_api_results_reach_the_cases(self):
        cases = self.put("t.md", CASES.replace("| automated |", "| new |"))
        log = self.put("e.md", "| Case | Result (pass, fail, blocked, not run) |\n|---|---|\n"
                       "| TC-LOGIN-001 | pass |\n| TC-LOGIN-002 | blocked |\n")
        api = self.put("a.json", json.dumps([{"id": "TC-LOGIN-001", "passed": False}]))
        script = ("qa-run-and-report-tests", "update_status.py", cases, "--date", "2030-01-02")
        result = run(*script, "--log", log, "--api", api)
        self.assertEqual(result.returncode, 0, result.stderr)
        found = {c["ID"]: c["Status"] for c in table_rows(cases)}
        self.assertEqual(found["TC-LOGIN-001"], "fail (2030-01-02)")
        self.assertEqual(found["TC-LOGIN-002"], "blocked: run (2030-01-02)")
        self.assertEqual(found["TC-LOGIN-003"], "blocked: Q1")
        self.assertEqual(run("qa-write-test-cases", "check_testcases.py", cases).returncode, 0)
        self.assertNotEqual(run(*script).returncode, 0)

    @unittest.skipUnless(LIBS, WITH)
    def test_import_merged_excel(self):
        from openpyxl import Workbook

        book = Workbook()
        sheet = book.active
        sheet.append(["No", "ID", "Title", "Precondition", "Test", None])
        sheet.append([None, None, None, None, "Steps", "Expected result"])
        for area in ("A1:A2", "B1:B2", "C1:C2", "D1:D2", "E1:F1"):
            sheet.merge_cells(area)
        sheet.append([1, "TC-A-001", "t", "a\nb", "Click", "Dialog"])
        sheet.append([None, None, None, None, "Type", "Text"])
        sheet.append([None, None, None, None, "Click", "Home"])
        for area in ("A3:A5", "B3:B5", "C3:C5", "D3:D5"):
            sheet.merge_cells(area)
        sheet.append(["Module Admin"])
        sheet.merge_cells("A6:F6")
        sheet.append([2, "TC-A-001", "other", "", "x", "y"])
        book.save(self.dir / "m.xlsx")
        out = self.dir / "m.md"
        result = run("qa-write-test-cases", "import_testcases.py", self.dir / "m.xlsx", "--out", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        first, second = table_rows(out)
        self.assertEqual((first["ID"], first["Preconditions and data"]), ("TC-A-001", "a<br>b"))
        self.assertEqual(first["Steps"], "Click<br>Type<br>Click")
        self.assertEqual(second["Title"], "other")
        self.assertIn("skipped section row", result.stdout)
        broken = self.put("broken.xlsx", "not a zip")
        result = run("qa-write-test-cases", "import_testcases.py", broken, "--out", self.dir / "n.md")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, 1)

    def test_every_export_format_imports_back(self):
        source = self.put("c.md", CASES.replace("user |", "a \\| b |", 1))
        formats = ["csv", "tsv", "json", "md"] + (["xlsx", "docx"] if LIBS else [])
        for kind in formats:
            with self.subTest(kind):
                out, back = self.dir / f"o.{kind}", self.dir / f"back-{kind}.md"
                result = run("qa-write-test-cases", "export_testcases.py", source, "--out", out)
                self.assertEqual(result.returncode, 0, result.stderr)
                result = run("qa-write-test-cases", "import_testcases.py", out, "--out", back)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(list(table_rows(back)), list(table_rows(source)))

    @unittest.skipUnless(LIBS, WITH)
    def test_read_excel_metadata_and_word(self):
        from docx import Document
        from openpyxl import Workbook
        from openpyxl.comments import Comment

        book = Workbook()
        sheet = book.active
        for row in [["ID", "Title", "Steps"], ["TC-A-001", "t", "one"], [None, None, "two"], ["=1+1", "", ""]]:
            sheet.append(row)
        sheet.merge_cells("A2:A3")
        sheet.row_dimensions[4].hidden = True
        sheet["B2"].comment = Comment("hỏi BA", "qa")
        book.create_sheet("secret").sheet_state = "hidden"
        book.save(self.dir / "a.xlsx")
        result = run(None, "read_document.py", self.dir / "a.xlsx", "--json")
        first, second = json.loads(result.stdout)["tables"]
        self.assertEqual(first["rows"][2], ["TC-A-001", "", "two"])
        self.assertEqual(first["meta"]["comments"], {"B2": "hỏi BA"})
        self.assertEqual(first["meta"]["merged"], ["A2:A3"])
        self.assertEqual(first["meta"]["hidden_rows"], [4])
        self.assertEqual(first["meta"]["formulas"], {"A4": "=1+1"})
        self.assertEqual(second["meta"]["state"], "hidden")

        document = Document()
        document.add_heading("Spec", 1)
        document.add_table(rows=1, cols=2).rows[0].cells[0].text = "x"
        document.save(str(self.dir / "s.docx"))
        self.assertIn("# Spec", run(None, "read_document.py", self.dir / "s.docx").stdout)
        self.assertEqual(run(None, "read_document.py", self.put("old.doc", "x")).returncode, 1)

    def test_query_guard_for_servers_without_read_only_sessions(self):
        from db_query import check_read_only

        for sql in ("SELECT * FROM [drop] WHERE a = 'delete' -- update", "with x as (select 1 a) select * from x;"):
            check_read_only(sql)
        for sql in ("SELECT 1 DROP TABLE t", "with x as (select 1 a) delete from t", "select * into u from t",
                    "select 1; select 2", "select '/*' delete from t --*/", "select q'[it's]' from dual"):
            with self.subTest(sql), self.assertRaises(ValueError):
                check_read_only(sql)

    def test_query_saves_a_file(self):
        import sqlite3

        db = sqlite3.connect(self.dir / "d.db")
        db.execute("create table t(a, b)")
        db.execute("insert into t values (1, 'Hương')")
        db.commit()
        db.close()
        result = run(None, "db_query.py", "select * from t", "--url-env", "U", "--out", self.dir / "r.csv",
                     env={"U": f"sqlite:///{self.dir}/d.db"})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.dir / "r.csv").read_text(encoding="utf-8-sig").splitlines(), ["a,b", "1,Hương"])

    @unittest.skipUnless(LIBS, WITH)
    def test_extra_columns_and_team_template(self):
        from openpyxl import Workbook, load_workbook
        from openpyxl.styles import Font

        book = Workbook()
        sheet = book.active
        sheet.append(["ID", "Module", "Steps", "Expected result", "Result", None])
        sheet.append([None, None, None, None, "Round 1", "Round 2"])
        for area in ("A1:A2", "B1:B2", "C1:C2", "D1:D2", "E1:F1"):
            sheet.merge_cells(area)
        sheet.append(["TC-A-001", "Auth", "x", "y", "OK", "NG"])
        book.save(self.dir / "team.xlsx")
        cases = self.dir / "c.md"
        result = run("qa-write-test-cases", "import_testcases.py", self.dir / "team.xlsx", "--out", cases)
        self.assertEqual(result.returncode, 0, result.stderr)
        (case,) = table_rows(cases)
        self.assertEqual((case["Module"], case["Result / Round 1"], case["Result / Round 2"]), ("Auth", "OK", "NG"))

        template = Workbook()
        sheet = template.active
        sheet.append(["Company test sheet"])
        sheet.append(["No", "Các bước", "Kết quả mong đợi", "Module", "Người test"])
        sheet.append(["sample", "sample", "sample", "sample", "An"])
        sheet["B3"].font = Font(italic=True)
        template.save(self.dir / "tpl.xlsx")
        other = self.put("o.md", CASES)
        out = self.dir / "filled.xlsx"
        result = run("qa-write-test-cases", "export_testcases.py", cases, other, "--template", self.dir / "tpl.xlsx",
                     "--out", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("template column left as it was: Người test", result.stdout)
        self.assertIn("not in the template: Title", result.stdout)
        sheet = load_workbook(out).active
        self.assertEqual([sheet[f"{c}3"].value for c in "ABCDE"], ["TC-A-001", "x", "y", "Auth", "An"])
        self.assertEqual(sheet["A4"].value, "TC-LOGIN-001")
        self.assertTrue(sheet["B4"].font.italic)
        sheet = template.active
        sheet["A6"], sheet["B6"] = "Total", "=COUNTA(A3:A5)"
        sheet["D3"].font = sheet["E3"].font = Font(bold=True)
        template.save(self.dir / "foot.xlsx")
        out2 = self.dir / "foot-out.xlsx"
        script = ("qa-write-test-cases", "export_testcases.py")
        self.assertEqual(run(*script, cases, "--template", self.dir / "foot.xlsx", "--out", out2).returncode, 0)
        sheet = load_workbook(out2).active
        self.assertEqual((sheet["A6"].value, sheet["B6"].value), ("Total", "=COUNTA(A3:A5)"))
        result = run(*script, cases, other, "--template", self.dir / "foot.xlsx", "--out", self.dir / "no.xlsx")
        self.assertIn("do not fit above row 6", result.stderr)
        same = run("qa-write-test-cases", "export_testcases.py", cases, "--template", out, "--out", out)
        self.assertEqual(same.returncode, 1)

    @unittest.skipUnless(LIBS, WITH)
    def test_pdf_round_trip(self):
        out = self.dir / "c.pdf"
        result = run("qa-write-test-cases", "export_testcases.py", self.put("c.md", CASES), "--out", out)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        found = json.loads(run(None, "read_document.py", out, "--json").stdout)
        self.assertIn("TC-LOGIN-001", found["text"])
        self.assertIn("Đăng", found["text"])
        self.assertTrue(found["tables"])

    @unittest.skipUnless(LIBS and importlib.util.find_spec("xlwt"), "needs xlwt to make the fixture")
    def test_read_old_excel(self):
        import xlwt

        book = xlwt.Workbook()
        sheet = book.add_sheet("s")
        sheet.write_merge(0, 1, 0, 0, "Hương")
        sheet.write(0, 1, 2)
        book.save(str(self.dir / "a.xls"))
        (found,) = json.loads(run(None, "read_document.py", self.dir / "a.xls", "--json").stdout)["tables"]
        self.assertEqual(found["rows"], [["Hương", "2"], ["Hương", ""]])
        self.assertEqual(found["filled"], [[1, 0]])

    def test_har_summary_masks_before_cutting(self):
        def entry(status, url, body):
            return {"startedDateTime": "t", "time": 12, "request": {"method": "GET", "url": url},
                    "response": {"status": status, "content": {"text": body}}}

        har = self.put("a.har", json.dumps({"log": {"entries": [
            entry(200, "http://x/ok", ""),
            entry(500, "http://x/a?token=s3cr3tvalue", '{"error": "boom", "password": "' + "p" * 600 + '"}')]}}))
        out = run("qa-report-bug", "har_summary.py", har).stdout
        self.assertIn("# Requests: 1 of 2", out)
        self.assertIn("boom", out)
        self.assertNotIn("s3cr3t", out)
        self.assertNotIn("pppp", out)

    def test_send_bug_previews_then_sends_once(self):
        hits = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                hits.append((self.path, dict(self.headers), json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(201)
                self.end_headers()
                self.wfile.write(json.dumps({"issue": {"id": 42}, "key": "QA-7"}).encode())

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        env = {"T_URL": f"http://127.0.0.1:{server.server_port}", "T_KEY": "k1", "T_USER": "a@b.test"}
        try:
            def send(bug, tracker, *more):
                return run("qa-report-bug", "send_bug.py", bug, "--to", tracker, "--project", "qa", "--url-env",
                           "T_URL", "--token-env", "T_KEY", *more, env=env)

            bug = self.put("b.md", "# Login: 500 on empty email\n\n- Severity: major\n\npassword: hunter22\n")
            preview = send(bug, "redmine")
            self.assertIn("NOT SENT", preview.stdout, preview.stderr)
            self.assertEqual(hits, [])
            self.assertIn("created", send(bug, "redmine", "--send").stdout)
            self.assertIn("/issues/42", bug.read_text(encoding="utf-8"))
            self.assertIn("already sent", send(bug, "redmine", "--send").stderr)
            other = self.put("c.md", "# Login: x\n\n## Steps\n1. Send `POST /a`\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
            self.assertIn("/browse/QA-7", send(other, "jira", "--user-env", "T_USER", "--send").stdout)
        finally:
            server.shutdown()
            server.server_close()
        (path, headers, data), (jira_path, jira_headers, jira) = hits
        for text in ("h1. Login: x", "h2. Steps", "# Send {{POST /a}}", "||a||b||", "|1 | 2|"[:0]):
            self.assertIn(text, jira["fields"]["description"])
        self.assertIn("h1. Login: 500", data["issue"]["description"])
        self.assertEqual((path, jira_path), ("/issues.json", "/rest/api/2/issue"))
        self.assertEqual(headers["X-Redmine-Api-Key"] if "X-Redmine-Api-Key" in headers else headers["X-Redmine-API-Key"], "k1")
        self.assertTrue(jira_headers["Authorization"].startswith("Basic "))
        self.assertNotIn("hunter22", data["issue"]["description"])
        self.assertNotEqual(run("qa-report-bug", "send_bug.py", self.put("d.md", "# a\n"), "--to", "redmine", "--project",
                                "qa", "--url-env", "U", env={"U": "http://tracker.example.com"}).returncode, 0)

    def serve(self, handler):
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_port}"

    def test_send_bug_attaches_files_and_masks_text(self):
        hits = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                hits.append((self.path, dict(self.headers), self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(201)
                self.end_headers()
                self.wfile.write(json.dumps({"upload": {"token": "t1"}, "issue": {"id": 1}, "key": "QA-1"}).encode())

            def log_message(self, *args):
                pass

        env = {"T_URL": self.serve(Handler), "T_KEY": "k"}
        log = self.put("app log.txt", "password: hunter22\n")
        for tracker, bug in (("redmine", self.put("a.md", "# Bug a\n")), ("jira", self.put("b.md", "# Bug b\n"))):
            args = (bug, "--to", tracker, "--project", "qa", "--url-env", "T_URL", "--token-env", "T_KEY", "--attach", log)
            self.assertIn("text, masked", run("qa-report-bug", "send_bug.py", *args, env=env).stdout)
            done = run("qa-report-bug", "send_bug.py", *args, "--send", env=env)
            self.assertEqual(done.returncode, 0, done.stderr)
        upload, issue, jira_issue, jira_file = hits
        self.assertEqual(upload[0], "/uploads.json?filename=app%20log.txt")
        self.assertEqual(json.loads(issue[2])["issue"]["uploads"], [{"token": "t1", "filename": "app log.txt"}])
        self.assertEqual(jira_file[0], "/rest/api/2/issue/QA-1/attachments")
        self.assertEqual(jira_file[1]["X-Atlassian-Token"], "no-check")
        for body in (upload[2], jira_file[2]):
            self.assertIn(b"password: ***", body)
            self.assertNotIn(b"hunter22", body)

    def test_send_bug_holds_unreviewed_recordings(self):
        env = {"T_URL": "http://127.0.0.1:1", "T_KEY": "k"}
        bug = self.put("a.md", "# Bug a\n")
        video, shot = self.dir / "a.webm", self.dir / "a.png"
        video.write_bytes(b"\x00video")
        shot.write_bytes(b"\x89PNG\x00")
        args = (bug, "--to", "redmine", "--project", "qa", "--url-env", "T_URL", "--token-env", "T_KEY")
        preview = run("qa-report-bug", "send_bug.py", *args, "--attach", video, env=env)
        self.assertIn("needs --reviewed", preview.stdout, preview.stderr)
        held = run("qa-report-bug", "send_bug.py", *args, "--attach", video, "--send", env=env)
        self.assertIn("cannot be masked", held.stderr)
        # Images and reviewed recordings get as far as the (closed) tracker.
        for extra in (("--attach", shot), ("--attach", video, "--reviewed")):
            sent = run("qa-report-bug", "send_bug.py", *args, *extra, "--send", env=env)
            self.assertNotIn("cannot be masked", sent.stderr)

    def test_api_check_form_files_raw_and_xml(self):
        seen = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append((self.headers["Content-Type"], self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.send_header("Content-Type", "application/xml")
                self.end_headers()
                self.wfile.write(b"<r><user><name>An</name></user></r>")

            def log_message(self, *args):
                pass

        base = self.serve(Handler)
        sys.path.insert(0, str(ROOT / "skills/qa-test-api-database/scripts"))
        import api_check

        self.put("up.txt", "hello")
        expect = {"status": 200, "headers": {"content-type": "xml"}, "contains": "<name>An", "xml": {"user/name": "An"}}
        requests = [{"form": {"a": "1 2"}}, {"form": {"a": "1"}, "files": {"f": "up.txt"}},
                    {"body": "<q/>", "headers": {"content-type": "text/xml"}}, {"body": "plain"}]
        checks = [{"id": str(i), "request": {"method": "POST", "path": "/", **r}, "expect": expect}
                  for i, r in enumerate(requests)]
        results = api_check.run(checks, base, folder=self.dir)
        self.assertEqual([r["problems"] for r in results], [[]] * 4)
        self.assertEqual(seen[0], ("application/x-www-form-urlencoded", b"a=1+2"))
        self.assertTrue(seen[1][0].startswith("multipart/form-data") and b"hello" in seen[1][1])
        self.assertEqual(seen[2], ("text/xml", b"<q/>"))
        self.assertEqual(seen[3], ("application/json", b'"plain"'))
        wrong = api_check.other_expectations({"xml": {"user/name": "B"}, "contains": ["zz"]}, {}, "<r/>")
        self.assertEqual(wrong, ["body does not contain 'zz'", "xml user/name missing"])

    def test_word_comments_and_images_are_read(self):
        try:
            import docx
            from docx.opc.constants import RELATIONSHIP_TYPE
            from PIL import Image
        except ImportError:
            self.skipTest("python-docx or Pillow not installed")
        if not hasattr(docx.Document(), "add_comment"):
            self.skipTest("this python-docx cannot write comments")
        picture = self.dir / "shot.png"
        Image.new("RGB", (4, 4)).save(picture)
        document = docx.Document()
        paragraph = document.add_paragraph("Lock after 5 tries")
        document.add_comment(paragraph.runs, text="Per user or per IP?", author="An")
        document.add_picture(str(picture))
        document.save(self.dir / "s.docx")
        from read_document import read

        result = read(self.dir / "s.docx", images=self.dir / "img")
        self.assertIn('- An on "Lock after 5 tries": Per user or per IP?', result["text"])
        self.assertIn("[image: ", result["text"])
        self.assertEqual(len(list((self.dir / "img").iterdir())), 1)

    def test_image_masking_picks_only_secret_words(self):
        from mask_evidence import secret_boxes

        words = [(1, "password:", "a"), (1, "hunter22", "b"), (2, "Email", "c"), (2, "an@x.test", "d"),
                 (3, "4111", "e"), (3, "1111", "f"), (3, "1111", "g"), (3, "1111", "h"), (4, "Login", "i")]
        self.assertEqual(secret_boxes(words), ["b", "d", "e", "f", "g", "h"])

    def test_xml_secrets_are_masked(self):
        from masking import mask

        self.assertEqual(mask('<a:password x="1">p1</a:password><name>An</name><token/>ok</x>'),
                         '<a:password x="1">***</a:password><name>An</name><token/>ok</x>')

    def test_masked_image_hides_the_text(self):
        try:
            from PIL import Image, ImageDraw, ImageFont
            font = ImageFont.load_default(size=28)
        except (ImportError, TypeError):
            self.skipTest("Pillow 10.1 or newer not installed")
        if not shutil.which("tesseract"):
            self.skipTest("tesseract not installed")
        image = Image.new("RGB", (640, 80), "white")
        ImageDraw.Draw(image).text((20, 20), "password: hunter22", fill="black", font=font)
        image.save(self.dir / "shot.png")
        done = subprocess.run([sys.executable, str(ROOT / "tools/qa/mask_evidence.py"), str(self.dir / "shot.png"),
                               "--out-dir", str(self.dir / "out")], capture_output=True, encoding="utf-8", check=False)
        self.assertIn("(1 words hidden", done.stdout, done.stderr)
        read = subprocess.run(["tesseract", str(self.dir / "out/shot.png"), "stdout"], capture_output=True,
                              encoding="utf-8", check=False).stdout
        self.assertNotIn("hunter22", read)
        self.assertIn("password", read)

    def test_import_reports_tables_it_cannot_read(self):
        sys.path.insert(0, str(ROOT / "skills/qa-write-test-cases/scripts"))
        from import_testcases import convert

        head = {"name": "page 1 table 1", "rows": [["ID", "Steps"], ["TC-A-001", "x"]], "meta": {}, "filled": []}
        more = {"name": "page 2 table 2", "rows": [["TC-A-002", "y"]], "meta": {}, "filled": []}
        odd = {"name": "Sheet2", "rows": [["Foo", "Bar"], ["1", "2"]], "meta": {}, "filled": []}
        cases, _, _, _, ignored = convert([head, more, odd], {})
        self.assertEqual([c["ID"] for c in cases], ["TC-A-001", "TC-A-002"])
        self.assertEqual(ignored, ["Sheet2 (2 rows): no test case header"])

    def test_convert_table_reads_markdown_json_and_csv(self):
        md = self.put("bugs.md", "# Open\n\n| ID | Note |\n|---|---|\n| B-1 | a \\| b<br>c |\n\n"
                      "```\n| not | a table |\n|---|---|\n```\n\n## Closed\n\n| ID |\n|:---|\n| B-2 |\n")
        out = self.dir / "one.json"
        self.assertEqual(run(None, "convert_table.py", md, "--out", out, "--table", 1).returncode, 0)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8")), [{"ID": "B-1", "Note": "a | b\nc"}])
        several = run(None, "convert_table.py", md, "--out", out)
        self.assertEqual(several.returncode, 1)
        self.assertIn("1 Open, 2 Closed", several.stderr)
        data = self.put("r.json", '{"total": 1, "items": [{"id": 1}, {"tags": ["x"]}]}')
        out = self.dir / "r.csv"
        self.assertEqual(run(None, "convert_table.py", data, "--out", out).returncode, 0)
        self.assertEqual(out.read_text(encoding="utf-8-sig").splitlines(), ["id,tags", '1,', ',"[""x""]"'])
        out = self.dir / "c.md"
        self.assertEqual(run(None, "convert_table.py", self.put("c.csv", "a,b\n1\n"), "--out", out).returncode, 0)
        self.assertIn("| 1 |  |", out.read_text(encoding="utf-8"))
        self.assertEqual(run(None, "convert_table.py", self.put("e.md", "no table"), "--out", out).returncode, 1)

    @unittest.skipUnless(LIBS, WITH)
    def test_convert_table_makes_one_sheet_per_table(self):
        from openpyxl import load_workbook
        md = self.put("t.md", "## A/B\n| x |\n|---|\n| =1 |\n\n## A/B\n| y |\n|---|\n| 2 |\n")
        out = self.dir / "t.xlsx"
        self.assertEqual(run(None, "convert_table.py", md, "--out", out).returncode, 0)
        book = load_workbook(out)
        self.assertEqual(book.sheetnames, ["A B", "A B1"])
        self.assertEqual(book["A B"]["A2"].value, "'=1")

    def test_exports_mask_and_drop_sensitive_columns(self):
        data = self.put("u.json", '[{"user": "an@example.com", "Password": "hunter", "note": "token=abc123", "n": 5}]')
        out = self.dir / "u.out.json"
        result = run(None, "convert_table.py", data, "--out", out, "--drop", "n")
        self.assertIn("3 values masked", result.stdout)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8")),
                         [{"user": "a***@example.com", "Password": "***", "note": "token=***"}])
        run(None, "convert_table.py", data, "--out", out, "--no-mask")
        self.assertIn("hunter", out.read_text(encoding="utf-8"))
        typo = run(None, "convert_table.py", data, "--out", self.dir / "x.json", "--drop", "passwrd")
        self.assertEqual(typo.returncode, 1)
        self.assertFalse((self.dir / "x.json").exists())
        cases = self.put("c.md", CASES.replace("| user | 1. Gọi API", "| an@example.com | 1. Gọi API"))
        out = self.dir / "c.csv"
        run("qa-write-test-cases", "export_testcases.py", cases, "--out", out)
        self.assertIn("an@example.com", out.read_text(encoding="utf-8-sig"))
        run("qa-write-test-cases", "export_testcases.py", cases, "--out", out, "--mask", "--drop", "Status")
        text = out.read_text(encoding="utf-8-sig")
        self.assertIn("a***@example.com", text)
        self.assertNotIn("automated", text)

    def test_mongo_queries_cannot_write(self):
        from db_query import check_mongo

        check_mongo({"aggregate": [{"$match": {"a": "$out"}}]})
        for query in ({"aggregate": [{"$out": "x"}]}, {"find": {"$where": "1"}},
                      {"aggregate": [{"$facet": {"a": [{"$lookup": {"pipeline": [{"$merge": "x"}]}}]}}]}):
            with self.subTest(str(query)), self.assertRaises(ValueError):
                check_mongo(query)

    def test_check_ui_tests(self):
        self.put("e2e/a.spec.ts", "test('TC-LOGIN-001 ok', async ({ page }) => {});\n")
        self.assertEqual(run("qa-automate-ui-tests", "check_ui_tests.py", self.dir / "e2e").returncode, 0)
        self.put("e2e/b.spec.ts", "test('no id', async ({ page }) => {\n  await page.waitForTimeout(1000);\n  await page.locator('#x').click();\n});\n")
        out = run("qa-automate-ui-tests", "check_ui_tests.py", self.dir / "e2e").stdout
        for text in ("fixed sleep", "locator inside a test", "no case ID"):
            self.assertIn(text, out)

    def test_summarize_results_with_rerun(self):
        xml = '<testsuite><testcase classname="t" name="test_TC_LOGIN_001">{}</testcase><testcase classname="t" name="test[TC-LOGIN-002]"/></testsuite>'
        first = self.put("1.xml", xml.format('<failure message="boom"/>'))
        second = self.put("2.xml", xml.format(""))
        out = json.loads(run("qa-run-and-report-tests", "summarize_results.py", first, "--rerun", second).stdout)
        self.assertEqual((out["total"], out["passed"], out["flaky"], out["failed"]), (2, 1, 1, 0))
        self.assertEqual(out["case_ids_run"], ["TC-LOGIN-001", "TC-LOGIN-002"])


    def test_regressions(self):
        sys.path.insert(0, str(ROOT / "skills/qa-test-api-database/scripts"))
        import api_check
        self.assertEqual(api_check.expand("${n}", {"n": 7}), 7)
        self.assertEqual(api_check.expand("/u/${n}", {"n": 7}), "/u/7")
        har = json.dumps({"postData": {"text": json.dumps({"password": "hunter2x", "email": "a@b.co"})}, "ts": 1767168000000, "card": "4111 1111 1111 1111"})
        masked = api_check.mask(har)
        self.assertNotIn("hunter2x", masked)
        self.assertNotIn("4111 1111", masked)
        self.assertIn("1767168000000", masked)
        ok = self.put("ok.md", CASES.replace("HTTP 200 và có id", "HTTP 200 OK"))
        self.assertEqual(run("qa-write-test-cases", "check_testcases.py", ok).returncode, 0)
        dup = self.put("d.xml", '<testsuites><testsuite hostname="chromium"><testcase classname="a" name="t"><failure message="x"/></testcase></testsuite><testsuite hostname="firefox"><testcase classname="a" name="t"/></testsuite></testsuites>')
        out = json.loads(run("qa-run-and-report-tests", "summarize_results.py", dup).stdout)
        self.assertEqual((out["total"], out["failed"]), (2, 1))
        result = run("qa-test-api-database", "make_test_data.py", "text", env={"PYTHONIOENCODING": "cp1252"})
        self.assertEqual(result.returncode, 0, result.stderr[-300:])

    def test_every_script_reports_the_release_version(self):
        release = json.loads((ROOT / "plugin.json").read_text())["version"]
        for script in [*ROOT.glob("skills/*/scripts/*.py"), *ROOT.glob("tools/qa/*.py")]:
            if "def main():" not in script.read_text(encoding="utf-8"):
                continue
            result = subprocess.run([sys.executable, "-B", str(script), "--version"], capture_output=True, text=True)
            self.assertEqual(result.stdout.strip(), release, f"{script.name}: {result.stderr}")

    def test_shared_tools_are_found_after_a_manual_copy(self):
        import shutil
        home = self.dir / ".agents"
        shutil.copytree(ROOT / "skills", home / "skills")
        source = self.put("c.md", CASES)
        script = home / "skills/qa-write-test-cases/scripts/check_testcases.py"
        missing = subprocess.run([sys.executable, "-B", str(script), str(source)], capture_output=True, text=True)
        self.assertIn("shared tools not found", missing.stderr)
        shutil.copytree(ROOT / "tools", home / "tools")
        found = subprocess.run([sys.executable, "-B", str(script), str(source)], capture_output=True, text=True)
        self.assertEqual(found.returncode, 0, found.stderr)

    def test_db_query_sqlite_reads_only(self):
        import sqlite3
        db = sqlite3.connect(self.dir / "a.db")
        db.execute("create table u(id int)")
        db.execute("insert into u values(1)")
        db.commit()
        db.close()
        env = {"DB": "sqlite:///" + (self.dir / "a.db").as_posix()}
        read = run(None, "db_query.py", "select id from u where id=?", "--url-env", "DB", "--params", "[1]", env=env)
        self.assertEqual(json.loads(read.stdout)["rows"], [{"id": 1}])
        for sql in ("delete from u", "select 1; delete from u", "with x as (select 1) delete from u"):
            self.assertEqual(run(None, "db_query.py", sql, "--url-env", "DB", env=env).returncode, 1, sql)


class CheckProse(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def check(self, text, *args):
        doc = self.dir / "qa" / "features" / "login" / "report.md"
        doc.parent.mkdir(parents=True, exist_ok=True)
        doc.write_text(text, encoding="utf-8")
        done = run(None, "check_prose.py", doc, *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [line.split(": ", 2)[1:] for line in done.stdout.splitlines()[:-1]]

    def test_reports_each_kind_with_its_line(self):
        found = self.check("A robust flow.\nNhìn chung ổn.\nFixed \u2014 mostly.\nDone \u2705\n"
                           "This is **very** bad.\nKhông chỉ chậm mà còn lỗi.\nMột số case fail.\n")
        self.assertEqual([kind for kind, _ in found],
                         ["banned", "banned", "dash", "emoji", "bold", "not-only", "vague"])

    def test_clean_facts_labels_code_and_quotes_pass(self):
        text = ("<!-- robust -->\n# Report\n- **Result:** 3 of 45 cases fail, some on Safari 17.\n"
                "| **Total** | 45 |\n> comprehensive, quoted from the spec\n`robust` flag\n"
                "```\nseamless log \u2014 output\n```\nRobustness was not checked.\n")
        self.assertEqual(self.check(text), [])

    def test_uses_the_phrase_list_of_the_project(self):
        shared = self.dir / "qa" / "shared"
        shared.mkdir(parents=True)
        (shared / "writing-style.md").write_text("## Banned phrases\n- synergy\n", encoding="utf-8")
        self.assertEqual(self.check("A robust synergy.\n"), [["banned", "synergy"]])

    def test_missing_file_fails(self):
        self.assertNotEqual(run(None, "check_prose.py", self.dir / "none.md").returncode, 0)


class InstallWritingSkill(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        path = ROOT / "skills" / "qa-setup-project" / "scripts" / "install_writing_skill.py"
        spec = importlib.util.spec_from_file_location("install_writing_skill", path)
        self.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.tool)
        self.served = {"SKILL.md": b"# Demo\n", "references/a.md": b"a\n"}
        self.catalog = {"demo": {"repo": "x/demo", "commit": "abc",
                                 "files": {k: hashlib.sha256(v).hexdigest() for k, v in self.served.items()}}}

    def install(self, name="demo", folder="qa"):
        fetch = lambda url: self.served[url.split("/abc/")[1]]
        return self.tool.install(name, self.root, folder, fetch=fetch, catalog=self.catalog)

    def test_writes_the_pinned_files_once(self):
        target = self.root / "qa" / "shared" / "writing-skills" / "demo"
        self.assertEqual(self.install()["installed"], "qa/shared/writing-skills/demo")
        self.assertEqual((target / "references" / "a.md").read_bytes(), b"a\n")
        (target / "SKILL.md").write_bytes(b"team edit\n")
        self.assertIn("already", self.install())
        self.assertEqual((target / "SKILL.md").read_bytes(), b"team edit\n")

    def test_changed_content_writes_nothing(self):
        self.served["references/a.md"] = b"run this\n"
        with self.assertRaises(ValueError):
            self.install()
        self.assertFalse((self.root / "qa").exists())

    def test_rejects_unknown_name_and_folder_outside_the_repository(self):
        with self.assertRaises(ValueError):
            self.install("other")
        with self.assertRaises(ValueError):
            self.install(folder="../out")

    def test_catalog_takes_markdown_and_licence_from_a_fixed_commit(self):
        for entry in self.tool.CATALOG.values():
            self.assertRegex(entry["commit"], r"^[0-9a-f]{40}$")
            self.assertIn("SKILL.md", entry["files"])
            self.assertIn("LICENSE", entry["files"])
            for name, digest in entry["files"].items():
                self.assertTrue(name == "LICENSE" or name.endswith(".md"), name)
                self.assertRegex(digest, r"^[0-9a-f]{64}$")


def script(skill, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "skills" / skill / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RecordSession(unittest.TestCase):
    def test_har_loses_cookies_and_passwords(self):
        entry = {"request": {"cookies": [{"name": "sid", "value": "abc123"}],
                             "postData": {"text": "user=a&password=hunter22"}},
                 "response": {"cookies": []}}
        text = script("qa-report-bug", "record_session").clean_har({"log": {"entries": [entry]}})
        self.assertNotIn("abc123", text)
        self.assertNotIn("hunter22", text)

    @unittest.skipUnless(importlib.util.find_spec("playwright"), "run with: uv run --with playwright")
    def test_records_steps_console_requests_and_video(self):
        tool = script("qa-report-bug", "record_session")
        page = (b"<label>User <input name=u></label><label>Password <input type=password></label>"
                b"<button onclick=\"console.error('boom'); fetch('/api')\">Sign in</button>")

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(500 if self.path == "/api" else 200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Set-Cookie", "sid=cookie-abc123")
                self.end_headers()
                self.wfile.write(b"broken" if self.path == "/api" else page)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        def drive(tab):
            tab.get_by_label("User").fill("tester1")
            tab.get_by_label("Password").fill("hunter22")
            tab.get_by_role("button", name="Sign in").click()
            tab.wait_for_timeout(1000)

        with tempfile.TemporaryDirectory() as out:
            result = tool.record(f"http://127.0.0.1:{server.server_port}/", out, headless=True, drive=drive)
            text = {name: (Path(out) / name).read_text(encoding="utf-8") for name in result["files"]}
            self.assertEqual(result["videos"], ["session.webm"])
            self.assertFalse((Path(out) / "session.raw.har").exists())
            for part in ('type "tester1" into "User"', 'type a hidden value into "Password"', 'click "Sign in"'):
                self.assertIn(part, text["steps.md"])
            self.assertIn("error: boom", text["console.log"])
            self.assertIn("500", text["requests.md"])
            for name, body in text.items():
                self.assertNotIn("hunter22", body, name)
                self.assertNotIn("cookie-abc123", body, name)


class FakeProcess:
    def __init__(self, command, stdout=None, stderr=None):
        self.command, self.returncode = command, None
        if "logcat" in command or "stream" in command:
            stdout.write(b"E app: password: hunter22\n")

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        self.returncode = 0

    terminate = wait

    def send_signal(self, number):
        self.returncode = 0


class RecordDevice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)
        self.tool = script("qa-report-bug", "record_device")
        self.processes, self.commands, self.time, self.ticks = [], [], 0, 0

    def popen(self, command, **kwargs):
        self.processes.append(FakeProcess(command, **kwargs))
        return self.processes[-1]

    def sleep(self, _):
        self.ticks += 1
        self.time += 180
        if self.ticks == 1:  # the first Android segment is full
            self.processes[-1].returncode = 0
        else:
            self.tool.stop(self.out)

    def record(self, platform):
        return self.tool.record(platform, self.out, popen=self.popen, sleep=self.sleep, clock=lambda: self.time,
                                run=lambda command, **kwargs: self.commands.append(command))

    def test_android_continues_after_180_seconds_and_masks_the_log(self):
        result = self.record("android")
        self.assertEqual(result["videos"], ["screen-1.mp4", "screen-2.mp4"])
        self.assertIn(["adb", "shell", "pkill", "-INT", "screenrecord"], self.commands)
        self.assertEqual(sum("pull" in c for c in self.commands), 2)
        self.assertEqual((self.out / "device.log").read_text(), "E app: password: ***\n")
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["device.log"])

    def test_ios_recorder_that_ends_by_itself_is_an_error(self):
        with self.assertRaises(ValueError):
            self.record("ios")
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["device.log", "recorder-errors.txt"])

    def test_stop_without_a_recording_fails(self):
        with self.assertRaises(ValueError):
            self.tool.stop(self.out)


if __name__ == "__main__":
    unittest.main()
