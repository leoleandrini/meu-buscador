import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
}

def buscar_cupons_mercado_livre():
    url = "https://www.mercadolivre.com.br/cupons"
    cupons = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            cards = soup.select('.coupons-card, .coupon-item, [class*="coupon"]')
            for card in cards:
                titulo = card.select_one('[class*="title"], [class*="description"]')
                codigo = card.select_one('[class*="code"]')
                desconto = card.select_one('[class*="discount"], [class*="amount"]')
                if titulo:
                    cupons.append({
                        'loja': 'Mercado Livre',
                        'codigo': codigo.text.strip() if codigo else 'RESGATAR NO SITE',
                        'descricao': titulo.text.strip(),
                        'desconto': desconto.text.strip() if desconto else 'Oferta Especial'
                    })
    except Exception as e:
        print(f"Erro ML: {e}")
    return cupons

def buscar_cupons_amazon():
    url = "https://www.amazon.com.br/cupons"
    cupons = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            cards = soup.select('.coupon-tile, [id*="coupon"]')
            for card in cards:
                desc = card.select_one('.coupon-title, .a-size-base')
                if desc and len(desc.text.strip()) > 5:
                    cupons.append({
                        'loja': 'Amazon',
                        'codigo': 'APLICAR NA PAGINA',
                        'descricao': desc.text.strip(),
                        'desconto': 'Cupom de Desconto'
                    })
    except Exception as e:
        print(f"Erro Amazon: {e}")
    return cupons

if __name__ == "__main__":
    print("Buscando cupons...")
    todos = buscar_cupons_mercado_livre() + buscar_cupons_amazon()
    with open('cupons.json', 'w', encoding='utf-8') as f:
        json.dump(todos, f, ensure_ascii=False, indent=4)
    print(f"Pronto! {len(todos)} cupons salvos em cupons.json.")