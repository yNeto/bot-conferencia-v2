import yaml
from pydantic import BaseModel
from typing import List

class MetasConfig(BaseModel):
    min_comentarios: int
    min_palavras_uteis: int
    limite_sorteio_links: int
    instagram_session_id: str

class AppConfig(BaseModel):
    timezone: str
    grupos_padrao: List[str]
    grupos_lista: List[str]
    painel_controle: str
    donos_imunes: List[str]
    metas: MetasConfig

def load_config() -> AppConfig:
    with open("config.yaml", "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return AppConfig(**data)

settings = load_config()