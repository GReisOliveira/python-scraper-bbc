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
        """Coleta links da página de notícias e agenda requests para cada artigo."""
        seen = set()

        for href in response.css("a::attr(href)").getall():
            url = urljoin(response.url, href)

            # aceitar só páginas da seção /news
            if "/news/" not in url:
                continue
            # pular vídeos e páginas live
            if "/av/" in url or "/live/" in url:
                continue
            # evitar duplicados
            if url in seen:
                continue
            seen.add(url)

            # agenda a visita ao artigo e chama parse_article
            yield response.follow(url, callback=self.parse_article)

            if len(seen) >= 20:   # pega até 20 links por execução (pode ajustar)
                break

    def parse_article(self, response):
        """Extrai título, autor e texto do artigo; limpa com BeautifulSoup."""
        # 1) título: a BBC usa meta tags e headers; tentamos algumas opções
        title = (
            response.css("h1::text").get()
            or response.css("meta[property='og:title']::attr(content)").get()
            or response.css("title::text").get()
        )

        # 2) autor: nem todo artigo tem; tentamos seletores comuns
        author = (
            response.css("[data-testid='byline-name']::text").get()
            or response.css("meta[name='byl']::attr(content)").get()
        )

        # 3) corpo: pegamos os blocos de conteúdo e limpamos com BeautifulSoup
        #    (seletores podem mudar; isso aqui funciona para boa parte das páginas)
        html_blocks = response.css("article, main, .ssrcss-uf6wea-RichTextComponentWrapper").getall()
        if not html_blocks:
            html_blocks = response.css("div[data-component='text-block']").getall()

        soup = BeautifulSoup(" ".join(html_blocks), "html.parser")
        # remove elementos supérfluos
        for tag in soup(["script", "style", "noscript", "figure", "svg"]):
            tag.decompose()
        # junta parágrafos
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all(["p", "h2", "li"])]
        text = "\n".join([t for t in paragraphs if t])

        item = ArticleItem()
        item["url"] = response.url
        item["title"] = (title or "").strip()
        item["author"] = (author or "").strip()
        item["text"] = text.strip()

        yield item
