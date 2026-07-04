import re
from bot.config import settings

CONECTIVOS = {
    "o", "a", "os", "as", "um", "uma", "uns", "umas", 
    "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas", 
    "por", "para", "com", "sem", "e", "ou", "mas", "porém", "que", "se"
}

def validar_qualidade_comentario(texto: str) -> bool:
    texto_limpo = re.sub(r'[^\w\s]', '', texto.lower())
    palavras = texto_limpo.split()
    
    palavras_uteis = [p for p in palavras if p not in CONECTIVOS]
    
    return len(palavras_uteis) >= settings.metas.min_palavras_uteis