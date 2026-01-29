# python-scraper-bbc

Projeto em Python que realiza **web scraping de notícias da BBC** utilizando **Scrapy**, armazena os dados em **PostgreSQL** e disponibiliza uma **API de busca com Flask** para consulta dos artigos coletados.

---

##  Visão Geral

Este projeto é dividido em duas partes principais:

1. **Crawler (Scrapy)**  
   Responsável por acessar páginas estruturadas da BBC, coletar links de notícias e extrair informações relevantes.

2. **API (Flask)**  
   Disponibiliza um endpoint HTTP para busca de artigos armazenados no banco de dados PostgreSQL.

---

##  Scrapy – Coleta de Dados

O crawler realiza scraping de páginas públicas e estruturadas da BBC e extrai:

- Título da notícia
- Autor (quando disponível)
- Texto do artigo
- URL
- Data de coleta

Os dados são persistidos automaticamente no banco PostgreSQL através de um **pipeline**.

 Sempre que o crawler for executado novamente, novos dados podem ser coletados conforme o conteúdo disponível no site.

---

##  Banco de Dados

- **Banco:** PostgreSQL  
- **Tabela:** `articles`

Campos principais:
- `id`
- `title`
- `author`
- `text`
- `url`
- `created_at`

---

##  API – Flask

A API permite consultar os dados armazenados no banco.

---

## Executando e Utilizando o Projeto

1. Crie e ative um ambiente virtual
2. Instale as dependências do projeto
3. Execute o crawler com Scrapy para coletar os dados
4. Inicie a API Flask

Após iniciar o servidor Flask, a API ficará disponível localmente.

Para buscar artigos no banco de dados, acesse no navegador ou em uma ferramenta de requisições HTTP:

http://127.0.0.1:5000/search?q=bbc
