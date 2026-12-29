"""Parse one verified 群众 directory. Never follow article links."""
import re
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

from . import Article, Issue, Journal

EDITIONS = {"qz": "思想理论版", "jczx": "决策资讯版"}
DIRECTORY = re.compile(
    r"https://www\.qunzh\.com/qzxlk/(qz|jczx)/(\d{4})/\2(\d{2})/", re.ASCII
)


def directory(url):
    match = DIRECTORY.fullmatch(url)
    if not match:
        raise ValueError("仅支持群众网官方单期目录地址（以 / 结尾）")
    return match.groups()


def fetch(url, timeout):
    directory(url)
    response = requests.get(url, timeout=timeout, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError(f"目录 HTTP {response.status_code}，已停止")
    return response.content


class Qunzh:
    def parse(self, data: bytes, url: str = "") -> Issue:
        code, year, number = directory(url)
        edition = EDITIONS[code]
        soup = BeautifulSoup(data.decode("utf-8"), "html.parser")
        heading = soup.find("h1")
        match = re.fullmatch(
            r"(\d{4})年第(\d+)期(?:（总第(\d+)期）)?",
            heading.get_text(strip=True) if heading else "",
        )
        if not match or match[1] != year or int(match[2]) != int(number):
            raise ValueError("期号与目录网址不符或页面结构变化")
        if not any(edition in a.get_text() for a in soup.select('a[href="../"]')):
            raise ValueError("无法确认目录版本")

        articles = []
        seen = set()
        column = ""
        for row in soup.select("ul.perl_lists > li"):
            if "lh_ft1" in row.get("class", []):
                column = row.get_text(strip=True)
                continue
            link = row.find("a", href=True)
            if not link:
                raise ValueError("目录链接缺失")
            target = urlsplit(urljoin(url, link["href"].strip()))
            href = target._replace(query="", fragment="").geturl()
            if not href.startswith(url) or not href.endswith(".html"):
                raise ValueError("发现非本期文章链接")
            if href in seen:
                continue
            seen.add(href)
            title = link.get("title") or link.get_text(strip=True)
            author = row.get_text(strip=True).removeprefix(link.get_text(strip=True))
            articles.append(Article(len(articles) + 1, title.strip(), href, column,
                                    author[1:].strip() if author.startswith("/") else ""))
        return Issue(Journal(code, "群众", edition), int(year), int(number), url,
                     tuple(articles), int(match[3]) if match[3] else None)
