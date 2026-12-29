import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from journals import Article, BodyProvider
from journals.qiushi import Qiushi
from journals.qunzh import Qunzh, fetch

URL = "https://www.qunzh.com/qzxlk/qz/2025/202501/"
PAGE = """<a href="../">《群众》（思想理论版）</a>
<h1>2025年第1期（总第700期）</h1>
<ul class="perl_lists"><li class="lh_ft1">示例栏目</li>
<li><a href="./202501/a.html" title="自建样例">自建…</a> /甲</li>
<li><a href="./202501/a.html#top">重复</a></li>
<li><a href="./202501/b.html">第二条</a></li></ul>"""


class CatalogTests(unittest.TestCase):
    def test_editions(self):
        for code, edition in [("qz", "思想理论版"), ("jczx", "决策资讯版")]:
            url = URL.replace("/qz/", f"/{code}/")
            issue = Qunzh().parse(PAGE.replace("思想理论版", edition).encode(), url)
            self.assertEqual((issue.journal.edition, issue.serial), (edition, 700))
            self.assertEqual(issue.articles, (
                Article(1, "自建样例", url + "202501/a.html", "示例栏目", "甲"),
                Article(2, "第二条", url + "202501/b.html", "示例栏目"),
            ))

    def test_reject_invalid_pages(self):
        for old, new in [("思想理论", "决策资讯"), ("第1期", "第2期"),
                         ("perl_lists", "unknown"), ("./202501/", "//example.org/")]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                Qunzh().parse(PAGE.replace(old, new).encode(), URL)

    @patch("journals.qunzh.requests.get")
    def test_stop_at_boundary(self, get):
        with self.assertRaises(ValueError):
            fetch(URL + "a.html", 5)
        get.assert_not_called()
        for status in (302, 403, 429):
            get.return_value.status_code = status
            with self.assertRaises(ValueError):
                fetch(URL, 5)
        self.assertEqual(get.call_count, 3)
        get.assert_called_with(URL, timeout=5, allow_redirects=False)

    def test_local_body_contract(self):
        class SampleBody:
            def blocks(self, article):
                return ({"t": "p", "runs": [{"x": article.title + "示例正文"}]},)

        provider: BodyProvider = SampleBody()
        article = Qunzh().parse(PAGE.encode(), URL).articles[0]
        self.assertEqual(provider.blocks(article)[0]["runs"][0]["x"], "自建样例示例正文")

    def test_legacy_cli(self):
        fixture = Path(__file__).parent / "fixture" / "issue.json"
        result = subprocess.check_output(
            [sys.executable, "-m", "journals", "qiushi", str(fixture)],
            cwd=fixture.resolve().parents[2],
        )
        doc = json.loads(result)
        self.assertEqual(doc["journal"]["name"], "求是")
        self.assertEqual(len(doc["articles"]), 2)
        self.assertNotIn("blocks", doc["articles"][0])

    def test_malformed_legacy(self):
        with self.assertRaises(ValueError):
            Qiushi().parse(b'{}')
