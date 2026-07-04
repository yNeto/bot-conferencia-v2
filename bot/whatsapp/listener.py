# bot/whatsapp/listener.py
import time
from datetime import datetime, date
from neonize.client import NewClient
from neonize.events import MessageEv
from neonize.utils.enum import Presence
from neonize.utils import build_jid  # <--- Importação para construir o contato privado adicionada
from bot.config import settings
from bot.core.parser import normalizar_id, extrair_dados_mensagem, eh_dono_imune
from bot.repo import estado

def enviar_mensagem_humana(client: NewClient, jid, texto: str):
    if not jid: return
    try:
        client.send_chat_presence(jid, Presence.COMPOSING, 0)
    except Exception:
        pass
        
    tempo_digitando = min(len(texto) / 65.0, 4.0)
    time.sleep(max(1.0, tempo_digitando))
    
    client.send_message(jid, texto)
    
    try:
        client.send_chat_presence(jid, Presence.PAUSED, 0)
    except Exception:
        pass

def configurar_listeners(client: NewClient):
    @client.event(MessageEv)
    def on_message(client: NewClient, message: MessageEv):
        if not message or not hasattr(message, 'Info'): return

        try:
            ts = message.Info.Timestamp
            segundos = ts.seconds if hasattr(ts, 'seconds') else ts
            if hasattr(ts, 'ToSeconds'): segundos = ts.ToSeconds()
            if datetime.fromtimestamp(float(segundos)).date() != date.today(): return
        except Exception: pass 

        texto = ""
        msg_type = message.Message
        if msg_type.conversation:
            texto = msg_type.conversation
        elif msg_type.extendedTextMessage and msg_type.extendedTextMessage.text:
            texto = msg_type.extendedTextMessage.text
        elif msg_type.imageMessage and msg_type.imageMessage.caption:
            texto = msg_type.imageMessage.caption
        elif msg_type.videoMessage and msg_type.videoMessage.caption:
            texto = msg_type.videoMessage.caption

        if not texto:
            return

        numero_remetente = normalizar_id(str(message.Info.MessageSource.Sender.User))
        is_group = message.Info.MessageSource.IsGroup
        chat_jid = message.Info.MessageSource.Chat
        
        nome_grupo = ""
        if is_group:
            try:
                info_chat = client.get_group_info(chat_jid)
                if hasattr(info_chat, 'GroupName'):
                    nome_grupo = getattr(info_chat.GroupName, 'Name', '')
                elif hasattr(info_chat, 'name'):
                    nome_grupo = info_chat.name
            except Exception: pass

        print(f"🎧 [Ouvido]: '{texto[:20]}...' | Grupo: '{nome_grupo}'")

        if not is_group:
            if estado.is_pendente(numero_remetente):
                arroba_fornecido = texto.strip().split()[0]
                if not arroba_fornecido.startswith("@"): arroba_fornecido = "@" + arroba_fornecido
                estado.resolver_arroba(numero_remetente, arroba_fornecido.lower())
                enviar_mensagem_humana(client, chat_jid, f"✅ Recebido! Seu usuário *{arroba_fornecido}* foi contabilizado.")
            return

        if nome_grupo == settings.painel_controle:
            from bot.painel.comandos import processar_comando
            processar_comando(client, message, texto)
            return

        if nome_grupo in settings.grupos_padrao:
            if eh_dono_imune(numero_remetente): return

            link, arrobas, apenas_curtir = extrair_dados_mensagem(texto)

            if link:
                if arrobas:
                    arroba_autor = arrobas[0]
                    estado.salvar_link(nome_grupo, numero_remetente, arroba_autor, link, apenas_curtir)
                    estado.marcar_status_membro(arroba_autor, numero_remetente, "pendente")
                else:
                    estado.salvar_arroba_pendente(numero_remetente)
                    texto_dm = (
                        f"🏢 *GLOBAL ASSESSORIA*\n\n"
                        f"Olá! Identificamos que você enviou seu link no grupo *{nome_grupo}* hoje, "
                        f"mas esqueceu de incluir o seu *@usuario* do Instagram.\n\n"
                        f"*Responda a esta mensagem aqui no privado apenas com o seu @ do Instagram*."
                    )
                    try:
                        # <--- CORREÇÃO APLICADA AQUI: Constrói o contato explícito para enviar a DM
                        jid_privado = build_jid(numero_remetente, "s.whatsapp.net")
                        enviar_mensagem_humana(client, jid_privado, texto_dm)
                    except Exception as e: 
                        print(f"⚠️ Erro na DM: {e}")

        elif nome_grupo in settings.grupos_lista:
            link, arrobas, apenas_curtir = extrair_dados_mensagem(texto)
            if link and not apenas_curtir:
                estado.salvar_link(nome_grupo, numero_remetente, "N/A", link, apenas_curtir)
            elif arrobas:
                if eh_dono_imune(numero_remetente): return
                for arroba in arrobas:
                    estado.salvar_link(nome_grupo, numero_remetente, arroba, "", False)