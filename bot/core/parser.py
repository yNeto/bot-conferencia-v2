import re
from typing import Optional, List, Tuple
from bot.config import settings

def normalizar_id(numero_sujo: str) -> str:
    if not numero_sujo:
        return ""
    numero_puro = str(numero_sujo).split(':')[0].split('@')[0]
    return f"{numero_puro}@s.whatsapp.net"

def eh_dono_imune(numero: str) -> bool:
    if not numero:
        return False
    numero_limpo = normalizar_id(numero)
    for final in settings.donos_imunes:
        if final in numero_limpo:
            return True
    return False

def extrair_dados_mensagem(texto: str) -> Tuple[Optional[str], List[str], bool]:
    texto_lower = texto.lower()
    
    link_match = re.search(r'(https?:\/\/(?:www\.)?instagram\.com\/[^\s]+)', texto)
    link = link_match.group(0) if link_match else None
    
    arrobas = re.findall(r'@[\w.]+', texto)
    arrobas = [a.lower() for a in arrobas]
    
    apenas_curtir = "apenas curtir" in texto_lower
    
    return link, arrobas, apenas_curtir