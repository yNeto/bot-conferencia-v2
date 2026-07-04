# bot/jobs/agendador.py
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from bot.jobs.fechamento import trancar_grupos_e_listar
from bot.jobs.auditoria import rodar_conferencia_agendada
from bot.repo.estado import limpar_banco_semanal

def iniciar_agendamentos(client):
    """Configura o relógio do sistema."""
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        func=trancar_grupos_e_listar,
        trigger=CronTrigger(day_of_week='mon-fri', hour=20, minute=2),
        args=[client],
        id="fechamento_20h"
    )

    scheduler.add_job(
        func=rodar_conferencia_agendada,
        trigger=CronTrigger(hour=22, minute=0),
        args=[client, 22],
        id="auditoria_22h"
    )

    scheduler.add_job(
        func=rodar_conferencia_agendada,
        trigger=CronTrigger(hour=23, minute=0),
        args=[client, 23],
        id="auditoria_23h"
    )

    scheduler.add_job(
        func=rodar_conferencia_agendada,
        trigger=CronTrigger(hour=0, minute=0),
        args=[client, 0],
        id="auditoria_00h"
    )

    scheduler.add_job(
        func=limpar_banco_semanal,
        trigger=CronTrigger(day_of_week='sat', hour=0, minute=10),
        id="limpeza_semanal"
    )

    scheduler.start()
    print("⏰ Agendador de tarefas ativado com sucesso! (Faxina semanal configurada)")