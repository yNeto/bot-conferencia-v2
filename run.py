import logging
from bot.whatsapp.cliente import BotWhatsApp
from bot.jobs.agendador import iniciar_agendamentos

logging.getLogger("apscheduler").setLevel(logging.WARNING)

if __name__ == "__main__":
    print("🚀 Iniciando o Sistema Global Assessoria (V2 Python)...")
    
    bot = BotWhatsApp()
    
    iniciar_agendamentos(bot.client)
    
    try:
        bot.start()
    except KeyboardInterrupt:
        print("\n🛑 Sistema encerrado manualmente pelo usuário.")