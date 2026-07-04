from neonize.client import NewClient
from bot.config import settings
from bot.repo import estado

def obter_jid_grupo(client: NewClient, nome_alvo: str) -> str:
    grupos = client.get_groups()
    for grupo in grupos:
        if grupo.Name == nome_alvo:
            return grupo.JID
    return None

def trancar_grupos_e_listar(client: NewClient):
    print("⏰ 20:02 - Iniciando fechamento dos grupos padrão...")
    
    for nome_grupo in settings.grupos_padrao:
        jid_grupo = obter_jid_grupo(client, nome_grupo)
        if not jid_grupo:
            continue
            
        print(f"🔒 Trancando {nome_grupo}...")
        client.set_group_announce(jid_grupo, True)
        
        submissoes = estado.obter_links_validos_do_grupo(nome_grupo)
        
        texto_lista = (
            "🏢 *GLOBAL ASSESSORIA - AUDITORIA DIÁRIA*\n\n"
            "Prezados membros, o envio de links está encerrado por hoje. "
            "Abaixo, a relação de participantes:\n\n"
        )
        
        for sub in submissoes:
            arroba = sub["dono_arroba"]
            if arroba == "N/A" or arroba == "":
                texto_lista += f"🔹 ⚠️ [ARROBA PENDENTE] - {sub['link']}\n"
            else:
                texto_lista += f"🔹 {arroba} - {sub['link']}\n"
                
        texto_lista += "\n⏳ A conferência começará em breve. Quem estiver com status [PENDENTE], verifique seu privado!"
        
        client.send_message(jid_grupo, texto_lista)