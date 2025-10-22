import os
import logging
import discord
from discord.ext import commands
from dotenv import load_dotenv

from src.domain.services.credential_service import CredentialService
from src.infrastructure.persistence.credential_repository_impl import PostgreSQLCredentialRepository
from src.infrastructure.persistence.database import Base, engine
from src.application.use_cases.credential_use_cases import (
    ListCredentialsUseCase,
    LoadCredentialUseCase,
    AddCredentialUseCase,
    UpdateCredentialUseCase,
    ListVersionsUseCase,
    LoadCredentialVersionUseCase
)
from src.application.commands.credential_commands import CredentialCommands


# Cargar variables de entorno
load_dotenv()

# Crear tablas en la base de datos
Base.metadata.create_all(bind=engine)

# Configuración del bot
intents = discord.Intents.default()
intents.message_content = True  # Habilitamos message_content en la versión actual
intents.dm_messages = True  # Aseguramos recepción de mensajes directos
bot = commands.Bot(command_prefix="/", intents=intents)

# Inicializar dependencias
credential_repository = PostgreSQLCredentialRepository()
credential_service = CredentialService(credential_repository)

# Inicializar casos de uso
list_credentials_use_case = ListCredentialsUseCase(credential_service)
load_credential_use_case = LoadCredentialUseCase(credential_service)
add_credential_use_case = AddCredentialUseCase(credential_service)
update_credential_use_case = UpdateCredentialUseCase(credential_service)
list_versions_use_case = ListVersionsUseCase(credential_service)
load_credential_version_use_case = LoadCredentialVersionUseCase(credential_service)


@bot.event
async def on_ready():
    """Evento que se ejecuta cuando el bot está listo."""
    logging.getLogger(__name__).info("Bot conectado", extra={"user": str(bot.user)})
    
    # Sincronizamos los comandos de aplicación (slash commands)
    await bot.tree.sync()
    logging.getLogger(__name__).info("Slash commands sincronizados")
    
    # Añadir comandos de credenciales
    if 'CredentialCommands' not in bot.cogs:
        await bot.add_cog(CredentialCommands(
            bot,
            list_credentials_use_case,
            load_credential_use_case,
            add_credential_use_case,
            update_credential_use_case,
            list_versions_use_case,
            load_credential_version_use_case
        ))
        logging.getLogger(__name__).info("Cog CredentialCommands añadido")
    else:
        logging.getLogger(__name__).info("Cog CredentialCommands ya estaba cargado; se omite")


def run_bot():
    """Ejecuta el bot de Discord."""
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise ValueError("No se encontró el token de Discord en las variables de entorno")
    
    logging.getLogger(__name__).info("Iniciando el bot de Discord")
    bot.run(token)
    logging.getLogger(__name__).info("Bot de Discord detenido")