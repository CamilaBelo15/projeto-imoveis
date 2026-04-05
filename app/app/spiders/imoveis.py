import scrapy
from app.items import ImovelItem
import re

class ImoveisSpider(scrapy.Spider):
    name = "imoveis"
    start_urls = ["https://amortecimobiliaria.com.br/imoveis/"]

    def parse(self, response):
        cards = response.xpath("//text()[contains(., 'REF:')]/ancestor::div[1]")

        for card in cards:
            textos = card.xpath(".//text()").getall()
            texto_limpo = " ".join([t.strip() for t in textos if t.strip()])

            item = ImovelItem()
            item["descricao"] = texto_limpo

            # modalidade
            if "VENDA" in texto_limpo:
                item["modalidade"] = "VENDA"
            elif "LOCAÇÃO" in texto_limpo:
                item["modalidade"] = "ALUGUEL"
            else:
                item["modalidade"] = None

            # tipo
            if "TIPO:" in texto_limpo:
                item["tipo"] = texto_limpo.split("TIPO:")[1].split("REF")[0].strip()
            else:
                item["tipo"] = None

            # valor
            item["valor"] = self.extrair_valor(texto_limpo)

            # metragem
            item["metragem"] = self.extrair_metragem(texto_limpo)

            # quartos, vagas, salas
            item["quantidade_quartos"] = self.extrair_numero(texto_limpo, "Quartos")
            item["quantidade_vagas"] = self.extrair_numero(texto_limpo, "Vagas")
            item["quantidade_salas"] = self.extrair_numero(texto_limpo, "Salas")

            link = card.xpath(".//a/@href").get()

            if link:
                item["link"] = response.urljoin(link)
                yield response.follow(link, self.parse_detail, meta={"item": item})
            else:
                yield item

    def parse_detail(self, response):
        item = response.meta["item"]

        textos = response.xpath("//text()").getall()
        texto_limpo = " ".join([t.strip() for t in textos if t.strip()])

        item["cidade"] = "Sinop"

        # 🔥 EXTRAÇÃO MAIS ROBUSTA
        item["bairro"] = self.buscar_campo(texto_limpo, "Bairro")
        item["rua"] = self.buscar_campo(texto_limpo, "Endereço")

        # fallback caso não tenha vindo do card
        if not item.get("quantidade_quartos"):
            item["quantidade_quartos"] = self.extrair_numero(texto_limpo, "Quartos")

        if not item.get("quantidade_vagas"):
            item["quantidade_vagas"] = self.extrair_numero(texto_limpo, "Vagas")

        if not item.get("quantidade_salas"):
            item["quantidade_salas"] = self.extrair_numero(texto_limpo, "Salas")

        yield item

    # =========================
    # FUNÇÕES AUXILIARES
    # =========================

    def extrair_valor(self, texto):
        match = re.search(r"R\$\s?([\d\.\,]+)", texto)

        if match:
            valor = match.group(1)
            valor = valor.replace(".", "").replace(",", ".")
            try:
                return float(valor)
            except:
                return None

        return None

    def extrair_metragem(self, texto):
        match = re.search(r"([\d\.]+)\s?m²", texto)
        if match:
            try:
                return float(match.group(1))
            except:
                return None
        return None

    def extrair_numero(self, texto, campo):
        match = re.search(rf"{campo}\s?(\d+)", texto)
        if match:
            return int(match.group(1))
        return None

    def buscar_campo(self, texto, campo):
        match = re.search(rf"{campo}[:\s]+([^\|]+)", texto)
        if match:
            return match.group(1).strip()
        return None