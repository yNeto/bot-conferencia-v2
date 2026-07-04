# bot/jobs/auditoria.py
import time
from datetime import date
from neonize.client import NewClient
from neonize.utils.enum import Presence
from bot.config import settings
from bot.repo import estado
from bot.instagram.auditor import auditar_grupo
from bot.jobs.fechamento import obter_jid_grupo

def formatar_data(data_iso: str) -> str:
    ano, mes, dia = data_iso.split('-')
    return f"{dia}/{mes}/{ano}"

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

def rodar_conferencia_agendada(client: NewClient, hora_atual: int, data_alvo: str = None):
    data_alvo = data_alvo or date.today().isoformat()
    data_formatada = formatar_data(data_alvo)
    
    print(f"⏰ Conferência Global Iniciada ({data_formatada}) | Hora Lógica: {hora_atual}:00")
    
    jid_painel = obter_jid_grupo(client, settings.painel_controle)
    todos_os_grupos = settings.grupos_padrao + settings.grupos_lista
    
    for nome_grupo in todos_os_grupos:
        jid_grupo = obter_jid_grupo(client, nome_grupo)
        if not jid_grupo: continue
            
        try:
            placar = auditar_grupo(nome_grupo, data_alvo)
        except Exception:
            enviar_mensagem_humana(client, jid_painel, f"⚠️ *ALERTA DE SEGURANÇA*\nA conferência de {nome_grupo} foi abortada!\nFalha de conexão com a Meta/Instagram.")
            continue
            
        pendencias_gerais = False
        texto_publico = f"🏢 *GLOBAL ASSESSORIA - AVISO DE PENDÊNCIAS ({hora_atual if hora_atual != 0 else '00'}:00)*\n\nAtenção! Os participantes abaixo ainda não cumpriram as metas estabelecidas na data {data_formatada}:\n\n"
        texto_painel = f"📊 *GLOBAL ASSESSORIA - Relatório ({data_formatada})*\nGrupo: {nome_grupo}\n\n"
        
        if not placar:
            enviar_mensagem_humana(client, jid_painel, f"✅ Ninguém devendo em {nome_grupo} ({data_formatada}).")
        else:
            for arroba, dados in placar.items():
                presencas = dados["presencas"]
                fracos = dados["comentarios_fracos"]
                
                if presencas >= settings.metas.min_comentarios and fracos < 2:
                    estado.marcar_status_membro(arroba, "N/A", "aprovado", data_alvo)
                    texto_painel += f"✅ {arroba}\n"
                else:
                    pendencias_gerais = True
                    texto_publico += f"👤 (IG: {arroba})\n"
                    texto_painel += f"❌ {arroba}\n"
                    
            texto_publico += "\nSolicitamos a regularização das interações para evitar penalidades contratuais."
            
            if pendencias_gerais:
                enviar_mensagem_humana(client, jid_grupo, texto_publico)
            
            enviar_mensagem_humana(client, jid_painel, texto_painel)
                
        if hora_atual == 0 and data_alvo == date.today().isoformat():
            if not pendencias_gerais:
                texto_reabertura = (
                    "🏢 *GLOBAL ASSESSORIA - INFORME DE REABERTURA*\n\n"
                    "Prezados membros, a conferência foi finalizada com excelência. Todos cumpriram as métricas.\n\n"
                    "🔓 *O grupo está oficialmente REABERTO.*\n\n"
                    "⏰ *Janela de Postagens:* Das *08h00 às 20h00*.\n"
                    "⚠️ *REGRAS DE CONDUTA* ⚠️\n"
                    "🚫 *Zero Conversa:* É proibido enviar mensagens aqui.\n"
                    "📲 *Suporte:* Exclusivo no privado da administração."
                )
                enviar_mensagem_humana(client, jid_grupo, texto_reabertura)
                client.set_group_announce(jid_grupo, False) 
            else:
                enviar_mensagem_humana(client, jid_painel, f"⚠️ *ATENÇÃO*: {nome_grupo} não foi reaberto pois há pendências.")