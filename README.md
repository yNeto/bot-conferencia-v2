# Global Assessoria - Bot de Auditoria V2

Um sistema robusto e automatizado de **Web Scraping e Gerenciamento de Comunidades** construído em Python. Este bot integra o WhatsApp e o Instagram para realizar a auditoria diária de engajamento em grupos de networking, garantindo o cumprimento de métricas de qualidade.

## Arquitetura e Tecnologias

A V2 foi completamente reescrita para garantir isolamento de responsabilidades, tolerância a falhas e comportamento humanizado ("Anti-Ban").

* **Linguagem:** Python 3.11+
* **WhatsApp Core:** [Neonize](https://github.com/krypton-byte/neonize) (Conexão via Sockets/Baileys, dispensando uso de navegadores pesados).
* **Instagram Scraper:** [Instagrapi](https://github.com/adw0rd/instagrapi) (Scraping avançado com suporte a proxy e mobile fingerprinting).
* **Banco de Dados:** SQLite3 (Escrita via WAL Mode para alta concorrência assíncrona).
* **Agendamento:** APScheduler (Cron jobs rodando em background).
* **Fuzzy Matching:** `thefuzz` para tolerância a pequenos erros de digitação nos @arrobas dos usuários.
* **Infraestrutura:** Docker & Docker Compose com mapeamento de volumes locais.

## Principais Funcionalidades

- **Monitoramento em Tempo Real:** Um *listener* assíncrono escuta os grupos autorizados e registra os links submetidos no banco de dados isolado.
- **Auditoria Automatizada (Cron Jobs):** Em horários programados (ex: 22h, 23h, 00h), o sistema varre o Instagram em busca dos links do dia, extrai até 250 comentários por postagem e cruza com a lista de membros pendentes.
- **Análise de Qualidade Semântica:** Filtra comentários classificados como spam ou "fracos" (ex: "Top", "Lindo", emojis isolados).
- **Humanização (Stealth Mode):** - Simula *Jittering* (variações aleatórias numéricas) nas requisições da Meta.
  - Implementa *Deep Warm-up* interagindo com o feed principal antes das auditorias.
  - O WhatsApp emite status de `Digitando...` com latência proporcional ao tamanho do texto gerado.
- **Painel de Controle Interno:** Interface via chat privado para forçar varreduras (`!cobrar`), extrair dados silenciados (`!relatorio`), reabrir catracas (`!abrir`) e auditar o passado (`!conferir_data DD/MM/AAAA`).

## Como Executar (Ambiente Docker)

A partir da V2, o sistema utiliza **Docker** e **Docker Compose** para isolar o ambiente, garantindo que o bot corra de forma idêntica em desenvolvimento e em produção (VPS).

### Pré-requisitos
* [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado e em execução (ou Docker Engine no Linux).

### Passos para Inicialização

1. Clone o repositório:
   ```bash
   git clone [https://github.com/seu-usuario/global-assessoria-bot.git](https://github.com/seu-usuario/global-assessoria-bot.git)
   cd bot-conferencia-v2
Crie e configure o seu arquivo config.yaml na raiz do projeto (utilize o config.example.yaml como base para os dados).

Construa a imagem e inicialize o container em segundo plano (background):

Bash
docker compose up -d --build
Acompanhe os logs no terminal para capturar o QR Code do WhatsApp (necessário apenas na primeira conexão):

Bash
docker compose logs -f bot-v2