import os
import logging
import requests
from dotenv import load_dotenv
from supabase import create_client, Client

# Configuração de Logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_config():
    """Carrega as variáveis de ambiente."""
    load_dotenv()
    config = {
        "supabase_url": os.getenv("SUPABASE_URL"),
        "supabase_key": os.getenv("SUPABASE_KEY"),
        "zapi_instance_id": os.getenv("ZAPI_INSTANCE_ID"),
        "zapi_instance_token": os.getenv("ZAPI_INSTANCE_TOKEN"),
        "zapi_client_token": os.getenv("ZAPI_CLIENT_TOKEN"),
    }
    
    # Validação simples de variáveis obrigatórias
    missing = [k for k, v in config.items() if not v]
    if missing:
        raise ValueError(f"Variáveis de ambiente ausentes: {', '.join(missing)}")
    
    return config

def get_contacts(supabase: Client):
    """Busca os contatos no Supabase (limite de 3 conforme o desafio)."""
    try:
        logger.info("Buscando contatos no Supabase...")
        # Assume-se uma tabela chamada 'contacts' com colunas 'name' e 'phone'
        response = supabase.table("contacts").select("name, phone").limit(3).execute()
        return response.data
    except Exception as e:
        logger.error(f"Erro ao buscar contatos: {e}")
        return []

def send_zapi_message(config, phone, name):
    """Envia mensagem via Z-API."""
    url = f"https://api.z-api.io/instances/{config['zapi_instance_id']}/token/{config['zapi_instance_token']}/send-text"
    
    headers = {
        "Content-Type": "application/json",
        "Client-Token": config['zapi_client_token']
    }
    
    payload = {
        "phone": phone,
        "message": f"Olá, {name} tudo bem com você?"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        logger.info(f"Mensagem enviada com sucesso para {name} ({phone})")
        return True
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro ao enviar mensagem para {name}: {e}")
        return False

def main():
    try:
        config = load_config()
        
        # Inicializa cliente Supabase
        supabase: Client = create_client(config["supabase_url"], config["supabase_key"])
        
        contacts = get_contacts(supabase)
        
        if not contacts:
            logger.warning("Nenhum contato encontrado para processar.")
            return

        logger.info(f"Processando {len(contacts)} contato(s)...")
        
        for contact in contacts:
            name = contact.get("name")
            phone = contact.get("phone")
            
            if name and phone:
                send_zapi_message(config, phone, name)
            else:
                logger.warning(f"Contato inválido pulado: {contact}")

    except Exception as e:
        logger.critical(f"Falha na execução do script: {e}")

if __name__ == "__main__":
    main()
