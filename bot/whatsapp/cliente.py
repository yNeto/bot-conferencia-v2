from neonize.client import NewClient
import logging
from bot.whatsapp.listener import configurar_listeners

logging.basicConfig(level=logging.INFO)

class BotWhatsApp:
    def __init__(self):
        self.client = NewClient("wa_session.sqlite3")
        
        configurar_listeners(self.client)
        
    def start(self):
        print("⏳ Conectando ao WhatsApp... O QR Code deve aparecer abaixo se for a primeira vez.")
        self.client.connect()
        print("✅ Cliente WhatsApp conectado e escutando os grupos!")