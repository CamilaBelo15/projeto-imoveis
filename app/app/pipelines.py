import psycopg2

class PostgresPipeline:

    def open_spider(self, spider):
        self.conn = psycopg2.connect(
            host="localhost",
            database="imoveis",
            user="postgres",
            password="mantra15"  
        )
        self.cur = self.conn.cursor()

    def process_item(self, item, spider):
        self.cur.execute("""
            INSERT INTO imoveis (
                descricao, cidade, rua, bairro, cep, numero,
                area_total, area_construida, valor, modalidade,
                tipo, finalidade, utilizacao,
                quantidade_suites, quantidade_quartos,
                quantidade_banheiros, quantidade_vagas,
                quantidade_salas
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            item.get("descricao"),
            item.get("cidade"),
            item.get("rua"),
            item.get("bairro"),
            item.get("cep"),
            item.get("numero"),
            item.get("area_total"),
            item.get("area_construida"),
            item.get("valor"),
            item.get("modalidade"),
            item.get("tipo"),
            item.get("finalidade"),
            item.get("utilizacao"),
            item.get("quantidade_suites"),
            item.get("quantidade_quartos"),
            item.get("quantidade_banheiros"),
            item.get("quantidade_vagas"),
            item.get("quantidade_salas"),
        ))

        self.conn.commit()
        return item

    def close_spider(self, spider):
        self.cur.close()
        self.conn.close()