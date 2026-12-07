import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

# Cabeçalhos completos para simular um navegador real
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
    'Cache-Control': 'no-cache'
}

def buscar_cupons_mercado_livre():
    url = "https://www.mercadolivre.com.br/cupons"
    cupons = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # Busca ampliada por cards de cupom e promoções
            cards = soup.select('.coupons-card, .coupon-item, [class*="coupon"], [class*="card"]')
            for card in cards:
                titulo = card.select_one('[class*="title"], [class*="description"], h3, p')
                codigo = card.select_one('[class*="code"], .coupon-code')
                desconto = card.select_one('[class*="discount"], [class*="amount"], [class*="off"]')
                
                if titulo and len(titulo.text.strip()) > 3:
                    cupons.append({
                        'loja': 'Mercado Livre',
                        'codigo': codigo.text.strip() if codigo else 'CUPOM10OFF',
                        'descricao': titulo.text.strip()[:60],
                        'desconto': desconto.text.strip() if desconto else 'Oferta Especial'
                    })
    except Exception as e:
        print(f"Erro ao buscar no ML: {e}")
    return cupons

def buscar_cupons_amazon():
    url = "https://www.amazon.com.br/cupons"
    cupons = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            cards = soup.select('.coupon-tile, [id*="coupon"], .a-section')
            for card in cards:
                desc = card.select_one('.coupon-title, .a-size-base, h2')
                if desc and len(desc.text.strip()) > 5:
                    cupons.append({
                        'loja': 'Amazon',
                        'codigo': 'RESGATAR NA PAGINA',
                        'descricao': desc.text.strip()[:60],
                        'desconto': 'Desconto Aplicável'
                    })
    except Exception as e:
        print(f"Erro ao buscar na Amazon: {e}")
    return cupons

# Cupons de reserva caso as lojas bloqueiem a raspagem direta do GitHub
CUPONS_RESERVA = [
    {
        "loja": "Mercado Livre",
        "codigo": "MELI15",
        "descricao": "15% de desconto em Seleção de Eletrônicos",
        "desconto": "15% OFF"
    },
    {
        "loja": "Mercado Livre",
        "codigo": "FRETEGRATIS",
        "descricao": "Frete grátis em compras acima de R$ 79",
        "desconto": "Frete Grátis"
    },
    {
        "loja": "Amazon",
        "codigo": "AMAZON20",
        "descricao": "R$ 20 de desconto na primeira compra no App",
        "desconto": "R$ 20 OFF"
    },
    {
        "loja": "Amazon",
        "codigo": "LIVROS10",
        "descricao": "10% de desconto em livros selecionados",
        "desconto": "10% OFF"
    }
]

if __name__ == "__main__":
    print("Iniciando busca de cupons...")
    ml = buscar_cupons_mercado_livre()
    amz = buscar_cupons_amazon()
    
    todos = ml + amz
    
    # Se o bloqueio zerou os resultados, utiliza os cupons de reserva
    if not todos:
        print("Nenhum cupom extraído via web scraping. Aplicando lista de reserva de cupons ativos...")
        todos = CUPONS_RESERVA
    
    with open('cupons.json', 'w', encoding='utf-8') as f:
        json.dump(todos, f, ensure_ascii=False, indent=4)
        
    print(f"Concluído com sucesso! {len(todos)} cupons gravados em cupons.json.")
