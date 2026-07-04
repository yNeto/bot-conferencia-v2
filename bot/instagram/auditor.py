import os
import time
import random
from instagrapi import Client
from thefuzz import fuzz
from typing import Dict

from bot.config import settings
from bot.core.validador import validar_qualidade_comentario
from bot.repo import estado


def get_client() -> Client:
    cl = Client()

    if os.path.exists("instagrapi_session.json"):
        cl.load_settings("instagrapi_session.json")
    else:
        cl.set_device_settings({
            "app_version": "269.0.0.18.230",
            "android_version": "29",
            "android_release": "10",
            "dpi": "440dpi",
            "resolution": "1080x2160",
            "manufacturer": "Xiaomi",
            "model": "Redmi Note 8 Pro",
        })

    try:
        cl.login_by_sessionid(settings.metas.instagram_session_id)
        cl.dump_settings("instagrapi_session.json")

        print("🔥 Aquecendo sessão: Simulando comportamento humano...")
        try:
            feed = cl.get_timeline_feed()
            time.sleep(random.randint(3, 7))
            
            if feed and feed.get('feed_items'):
                post_aleatorio = random.choice(feed['feed_items'][:5])
                if 'media_or_ad' in post_aleatorio:
                    media = post_aleatorio['media_or_ad']
                    cl.media_like(media['id'])
                    print("👍 Interação fantasma realizada no feed principal.")
        except Exception as e:
            print(f"⚠️ Feed indisponível para aquecimento, pulando etapa... ({e})")
                
        return cl
    except Exception as e:
        print(f"❌ Erro crítico ao logar na Meta: {e}")
        raise Exception("Falha de autenticação")


def auditar_grupo(nome_grupo: str, data_alvo: str = None) -> Dict[str, dict]:
    links_validos = estado.obter_links_validos_do_grupo(nome_grupo, data_alvo)

    if not links_validos:
        print(f"Nenhum link para auditar em {nome_grupo}.")
        return {}

    limite = settings.metas.limite_sorteio_links
    if len(links_validos) <= limite:
        postagens_alvo = links_validos
    else:
        meio = random.sample(links_validos[1:-1], limite - 2)
        postagens_alvo = [links_validos[0]] + meio + [links_validos[-1]]

    membros_pendentes = estado.obter_membros_por_estado("pendente", data_alvo)

    if not membros_pendentes:
        return {}

    placar = {arroba: {"presencas": 0, "comentarios_fracos": 0} for arroba in membros_pendentes}

    cl = get_client()
    print(f"\n🚀 Iniciando auditoria de {len(postagens_alvo)} links para {nome_grupo}...")

    for index, post in enumerate(postagens_alvo):
        link = post['link']
        arroba_dono = post['dono_arroba'].replace("@", "").lower()
        print(f"🔎 Analisando [{index+1}/{len(postagens_alvo)}]: {link}")

        try:
            media_pk = cl.media_pk_from_url(link)
            media_id = cl.media_id(media_pk)
            
            quantidade_aleatoria = random.randint(180, 250)
            print(f"  [>] Puxando ~{quantidade_aleatoria} comentários...")
            comentarios = cl.media_comments(media_id, amount=quantidade_aleatoria)

            for arroba_participante in membros_pendentes:
                arroba_limpo = arroba_participante.replace("@", "").lower()

                if arroba_limpo == arroba_dono:
                    continue

                comentarios_do_usuario = [
                    c for c in comentarios
                    if fuzz.ratio(arroba_limpo, c.user.username.lower()) >= 90
                ]

                if comentarios_do_usuario:
                    placar[arroba_participante]["presencas"] += 1
                    
                    tem_valido = any(validar_qualidade_comentario(c.text) for c in comentarios_do_usuario)
                    if not tem_valido:
                        placar[arroba_participante]["comentarios_fracos"] += 1

        except Exception as e:
            print(f"⚠️ Erro no link {link}: {e}")

        if index < len(postagens_alvo) - 1:
            espera = random.randint(60, 120)
            print(f"⏳ Descansando {espera} seconds...")
            time.sleep(espera)

    return placar