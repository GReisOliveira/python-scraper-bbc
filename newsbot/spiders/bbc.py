from urllib.parse import urljoin
from bs4 import BeautifulSoup
from ..items import ArticleItem
import scrapy
import re


class BbcSpider(scrapy.Spider):
    name = "bbc"
    allowed_domains = ["bbc.com", "www.bbc.com"]
    start_urls = ["https://www.bbc.com/news"]

    def parse(self, response):
        seen = set()

        for href in response.css("a::attr(href)").getall():
            url = urljoin(response.url, href)

            if url in seen:
                continue

            # artigo típico: /news/articles/xxxxxx ou /news/slug-12345678
            is_article = ("/news/articles/" in url) or re.search(r"/news/[^/]+-\d+$", url)

            # ignorar páginas de tópicos (ex: /news/topics/...)
            if "/news/topics/" in url:
                continue

            if not is_article:
                continue

            seen.add(url)

            # TEM que estar dentro do for
            yield response.follow(url, callback=self.parse_article)

            # parar após 20 links
            if len(seen) >= 20:
                break

    def parse_article(self, response):
        # 1) título
        title = (
            response.css("h1::text").get()
            or response.css("meta[property='og:title']::attr(content)").get()
            or response.css("title::text").get()
        )

        # 2) autor
        author = (
            response.css("[data-testid='byline-name']::text").get()
            or response.css("meta[name='byl']::attr(content)").get()
        )

        # 3) corpo (HTML -> texto)
        html_blocks = response.css(
            "article, main, .ssrcss-uf6wea-RichTextComponentWrapper"
        ).getall()

        if not html_blocks:
            html_blocks = response.css("div[data-component='text-block']").getall()

        soup = BeautifulSoup(" ".join(html_blocks), "html.parser")

        for tag in soup(["script", "style", "noscript", "figure", "svg"]):
            tag.decompose()

        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all(["p", "h2", "li"])]
        text = "\n".join([t for t in paragraphs if t])

        item = ArticleItem()
        item["url"] = response.url
        item["title"] = (title or "").strip()
        item["author"] = (author or "").strip()
        item["text"] = text.strip()

        yield item
