"""Shared metadata and local-only article content interface."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Journal:
    key: str
    name: str
    edition: str


@dataclass(frozen=True)
class Article:
    position: int
    title: str
    url: str
    column: str = ""
    author: str = ""


@dataclass(frozen=True)
class Issue:
    journal: Journal
    year: int
    number: int
    toc_url: str
    articles: tuple[Article, ...]
    serial: int | None = None

    def __post_init__(self):
        if self.year < 1 or self.number < 1 or not self.articles:
            raise ValueError("期号无效或目录为空")
        if any(not item.title.strip() for item in self.articles):
            raise ValueError("文章标题为空")


class Adapter(Protocol):
    def parse(self, data: bytes, url: str = "") -> Issue: ...


class BodyProvider(Protocol):
    def blocks(self, article: Article) -> tuple[dict, ...]: ...
