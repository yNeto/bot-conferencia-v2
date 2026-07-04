# bot/painel/comandos.py
import time
from datetime import datetime
from neonize.client import NewClient
from neonize.events import MessageEv
from neonize.utils.enum import Presence
from bot.jobs.auditoria import rodar_conferencia_agendada
from bot.jobs.fechamento import obter_jid_grupo
from bot.repo import estado
from bot.config import settings

def enviar_mensagem_humana(client: NewClient, jid, texto: str):
    if not jid: return
    try:
        # Avisa que está digitando (COMPOSING)
        client.send_chat_presence(jid, Presence.COMPOSING, 0)
    except Exception:
        pass
        
    tempo_digitando = min(len(texto) / 65.0, 4.0)
    time.sleep(max(1.0, tempo_digitando))
    
    client.send_message(jid, texto)
    
    try:
        # Tira o status de digitando (PAUSED)
        client.send_chat_presence(jid, Presence.PAUSED, 0)
    except Exception:
        pass

def processar_comando(client: NewClient, message: MessageEv, texto: str):
    args = texto.lower().strip().split()
    if not args: return

    comando = args[0]
    chat_jid = message.Info.MessageSource.Chat
    
    mapa_alvos = {
        "galaxy": settings.grupos_padrao[0] if len(settings.grupos_padrao) > 0 else "",
        "people": settings.grupos_padrao[1] if len(settings.grupos_padrao) > 1 else "",
        "listas": settings.grupos_lista[0] if len(settings.grupos_lista) > 0 else ""
    }

    if comando == "!ajuda":
        texto_ajuda = (
            "🏢 *GLOBAL ASSESSORIA - CENTRAL DE COMANDOS*\n\n"
            "Olá. Segue a relação dos comandos ativos no seu Painel de Controle:\n\n"
            "*COMANDOS DE CONFERÊNCIA:*\n"
            "🔸 *!relatorio [alvo]*: Balanço em tempo real (Silencioso).\n"
            "🔸 *!cobrar [alvo]*: Conferência instantânea e lista pública no grupo.\n"
            "🔸 *!abrir [alvo]*: Envia o informe institucional e destranca o grupo.\n"
            "🔸 *!conferir_data [alvo] [DD/MM/AAAA]*: Confere o histórico retroativamente.\n\n"
            "*CONTROLE E EXCEÇÕES:*\n"
            "🔸 *!isentar [@usuario]*: Isenta um perfil de cobranças.\n\n"
            "*ALVOS DISPONÍVEIS:*\n"
            "🔹 *galaxy* | 🔹 *people* | 🔹 *listas*"
        )
        enviar_mensagem_humana(client, chat_jid, texto_ajuda)
        return

    if comando == "!isentar":
        if len(args) < 2 or not args[1].startswith("@"):
            enviar_mensagem_humana(client, chat_jid, "❌ Sintaxe incorreta. Use: !isentar @usuario")
            return
            
        arroba = args[1].lower()
        estado.marcar_status_membro(arroba, "N/A", "isento")
        enviar_mensagem_humana(client, chat_jid, f"✅ Feito! O usuário *{arroba}* foi blindado.")
        return

    if comando in ["!relatorio", "!cobrar", "!abrir", "!conferir_data"]:
        if len(args) < 2 or args[1] not in mapa_alvos:
            enviar_mensagem_humana(client, chat_jid, f"❌ Alvo inválido. Use: {comando} [galaxy | people | listas]")
            return
            
        alvo = args[1]
        nome_grupo = mapa_alvos[alvo]
        jid_grupo = obter_jid_grupo(client, nome_grupo)

        if not jid_grupo:
            enviar_mensagem_humana(client, chat_jid, f"❌ O grupo '{nome_grupo}' não foi encontrado.")
            return

        enviar_mensagem_humana(client, chat_jid, f"⏳ Processando {comando} para {alvo.upper()}...")

        if comando == "!relatorio":
            rodar_conferencia_agendada(client, 22) 
        elif comando == "!cobrar":
            rodar_conferencia_agendada(client, 22)
        elif comando == "!abrir":
            texto_reabertura = (
                "🏢 *GLOBAL ASSESSORIA - INFORME DE REABERTURA*\n\n"
                "🔓 *O grupo está oficialmente REABERTO.*\n"
                "⏰ *Janela de Postagens:* Das *08h00 às 20h00*.\n"
                "🚫 *Zero Conversa.*"
            )
            enviar_mensagem_humana(client, jid_grupo, texto_reabertura)
            client.set_group_announce(jid_grupo, False)
            
        elif comando == "!conferir_data":
            if len(args) < 3:
                enviar_mensagem_humana(client, chat_jid, "❌ Faltou a data. Use: !conferir_data [alvo] [DD/MM/AAAA]")
                return
            try:
                data_string = args[2]
                data_iso = datetime.strptime(data_string, "%d/%m/%Y").date().isoformat()
                enviar_mensagem_humana(client, chat_jid, f"⏳ Buscando arquivos da data {data_string}...")
                rodar_conferencia_agendada(client, 22, data_alvo=data_iso)
            except ValueError:
                enviar_mensagem_humana(client, chat_jid, "❌ Data inválida! Use o formato DD/MM/AAAA.")