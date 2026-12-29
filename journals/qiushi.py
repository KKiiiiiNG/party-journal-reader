"""Read local extract.py output without fetching or exporting article bodies."""
import json

from . import Article, Issue, Journal


class Qiushi:
    def parse(self, data: bytes, url: str = "") -> Issue:
        try:
            doc = json.loads(data)
            info = doc["issue"]
            articles = tuple(
                Article(i, row["title"].strip(), row.get("url", ""),
                        row.get("column", ""), row.get("author", ""))
                for i, row in enumerate(doc["articles"], 1)
            )
            return Issue(Journal("qiushi", "求是", ""), int(info["year"]),
                         int(info["no"]), info["toc_url"], articles)
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            raise ValueError("无法读取求是期号或文章列表") from exc
