from typing import List, Dict, Optional
from datetime import date
from bot.db import get_db_connection

def hoje() -> str:
    return date.today().isoformat()

def salvar_arroba_pendente(numero: str):
    with get_db_connection() as conn:
        conn.execute(
            "REPLACE INTO memoria_arrobas (numero, arroba, status, data_registro) VALUES (?, '', 'pendente', ?)",
            (numero, hoje())
        )
        conn.commit()

def resolver_arroba(numero: str, arroba: str):
    with get_db_connection() as conn:
        conn.execute(
            "UPDATE memoria_arrobas SET arroba = ?, status = 'resolvido' WHERE numero = ?",
            (arroba, numero)
        )
        conn.commit()

def is_pendente(numero: str) -> bool:
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT 1 FROM memoria_arrobas WHERE numero = ? AND status = 'pendente' AND data_registro = ?",
            (numero, hoje())
        ).fetchone()
        return bool(row)

def marcar_status_membro(arroba: str, numero: str, estado: str, data_alvo: str = None):
    data_alvo = data_alvo or hoje()
    with get_db_connection() as conn:
        conn.execute(
            "REPLACE INTO status_membros (arroba, numero, estado, data_registro) VALUES (?, ?, ?, ?)",
            (arroba, numero, estado, data_alvo)
        )
        conn.commit()

def obter_membros_por_estado(estado: str, data_alvo: str = None) -> List[str]:
    data_alvo = data_alvo or hoje()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT arroba FROM status_membros WHERE estado = ? AND data_registro = ?", 
            (estado, data_alvo)
        ).fetchall()
        return [row['arroba'] for row in rows]

def salvar_link(grupo: str, numero_autor: str, arroba_autor: str, link: str, apenas_curtir: bool):
    with get_db_connection() as conn:
        existente = conn.execute("SELECT 1 FROM submissoes WHERE link = ? AND data_registro = ?", (link, hoje())).fetchone()
        if not existente:
            conn.execute(
                "INSERT INTO submissoes (grupo, numero_autor, arroba_autor, link, apenas_curtir, data_registro) VALUES (?, ?, ?, ?, ?, ?)",
                (grupo, numero_autor, arroba_autor, link, apenas_curtir, hoje())
            )
            conn.commit()

def obter_links_validos_do_grupo(grupo: str, data_alvo: str = None) -> List[Dict]:
    data_alvo = data_alvo or hoje()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT link, arroba_autor FROM submissoes WHERE grupo = ? AND apenas_curtir = 0 AND data_registro = ?",
            (grupo, data_alvo)
        ).fetchall()
        return [{"link": r["link"], "dono_arroba": r["arroba_autor"]} for r in rows]
    
def limpar_banco_semanal():
    with get_db_connection() as conn:
        conn.execute("DELETE FROM memoria_arrobas")
        conn.execute("DELETE FROM status_membros")
        conn.execute("DELETE FROM submissoes")
        conn.commit()
        conn.execute("VACUUM")