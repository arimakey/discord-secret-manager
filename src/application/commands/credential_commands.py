import discord
import logging
from discord.ext import commands
from typing import Dict, List, Optional

from src.application.use_cases.credential_use_cases import (
    ListCredentialsUseCase,
    LoadCredentialUseCase,
    AddCredentialUseCase,
    UpdateCredentialUseCase,
    ListVersionsUseCase,
    LoadCredentialVersionUseCase,
)


class CredentialCommands(commands.Cog):
    """Comandos de Discord para gestionar credenciales."""
    
    def __init__(
        self,
        bot: commands.Bot,
        list_credentials_use_case: ListCredentialsUseCase,
        load_credential_use_case: LoadCredentialUseCase,
        add_credential_use_case: AddCredentialUseCase,
        update_credential_use_case: UpdateCredentialUseCase,
        list_versions_use_case: ListVersionsUseCase,
        load_credential_version_use_case: LoadCredentialVersionUseCase,
    ):
        self.bot = bot
        self.list_credentials_use_case = list_credentials_use_case
        self.load_credential_use_case = load_credential_use_case
        self.add_credential_use_case = add_credential_use_case
        self.update_credential_use_case = update_credential_use_case
        self.list_versions_use_case = list_versions_use_case
        self.load_credential_version_use_case = load_credential_version_use_case
        
        # Datos temporales para el proceso de añadir credenciales
        self.adding_credentials: Dict[int, Dict] = {}
        self.logger = logging.getLogger(__name__)

    def _mask_value(self, value: str) -> str:
        """Enmascara un valor dejando visibles solo los extremos."""
        if not isinstance(value, str):
            value = str(value)
        n = len(value)
        if n <= 6:
            return "*" * n
        return f"{value[:2]}{'*' * (n - 6)}{value[-4:]}"

    def _storage_key(self, name: str, guild_id: int | None) -> str:
        """Convierte un nombre lógico en clave de almacenamiento por servidor."""
        return f"{guild_id}:{name}" if guild_id is not None else name

    def _from_storage_key(self, stored_name: str) -> tuple[int | None, str]:
        """Extrae (guild_id, nombre) desde la clave almacenada."""
        if ":" in stored_name:
            prefix, rest = stored_name.split(":", 1)
            try:
                return int(prefix), rest
            except ValueError:
                return None, stored_name
        return None, stored_name
    
    @commands.hybrid_group(name="keys", invoke_without_command=True)
    async def keys(self, ctx):
        """Comando principal para gestionar credenciales."""
        embed = discord.Embed(
            title="Comandos Disponibles",
            description="Estos son los comandos que puedes usar para gestionar tus credenciales:",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="/keys list", 
            value="Muestra todas las credenciales almacenadas", 
            inline=False
        )
        
        embed.add_field(
            name="/keys load [nombre]", 
            value="Carga y muestra las credenciales de un servicio específico", 
            inline=False
        )
        
        embed.add_field(
            name="/keys add [nombre]", 
            value="Inicia el proceso para añadir nuevas credenciales", 
            inline=False
        )
        
        embed.set_footer(text="Usa estos comandos para gestionar tus credenciales de forma segura")
        
        await ctx.send(embed=embed)
        
    @keys.command(name="list")
    async def keys_list(self, ctx):
        """Lista todas las credenciales disponibles."""
        await self._list_credentials(ctx)
        
    @keys.command(name="load")
    async def keys_load(self, ctx, name: str):
        """Carga y muestra las credenciales de un servicio."""
        await self._load_credential(ctx, name)

    @keys.command(name="show")
    async def keys_show(self, ctx, name: str):
        """Envía por DM las credenciales sin enmascarar."""
        # Permisos: requiere Manage Server (manage_guild)
        if ctx.guild is not None and not getattr(ctx.author.guild_permissions, "manage_guild", False):
            await ctx.send("⛔ No tienes permisos para usar este comando. Se requiere permiso de 'Gestionar servidor'.")
            return
        await self._show_credential(ctx, name)

    @keys.command(name="versions")
    async def keys_versions(self, ctx, name: str):
        """Lista las versiones disponibles de una credencial."""
        self.logger.info("Listando versiones", extra={"cred_name": name, "user_id": ctx.author.id})
        storage_name = self._storage_key(name, getattr(ctx.guild, "id", None))
        versions = self.list_versions_use_case.execute(storage_name)
        if not versions:
            await ctx.send(f"No hay versiones para '{name}'.")
            return
        embed = discord.Embed(
            title=f"Versiones de {name}",
            description="De mayor a menor",
            color=discord.Color.blue(),
        )
        embed.add_field(name="Versiones", value=", ".join(map(str, versions)), inline=False)
        await ctx.send(embed=embed)

    @keys.command(name="loadversion")
    async def keys_loadversion(self, ctx, name: str, version: int):
        """Muestra enmascarado una versión específica."""
        self.logger.info("Cargando credencial versión", extra={"cred_name": name, "version": version})
        storage_name = self._storage_key(name, getattr(ctx.guild, "id", None))
        values = self.load_credential_version_use_case.execute(storage_name, version)
        if not values:
            await ctx.send(f"No se encontró la versión {version} de '{name}'.")
            return
        embed = discord.Embed(
            title=f"Credenciales de {name} (v{version})",
            color=discord.Color.blue(),
        )
        for key, value in values.items():
            embed.add_field(name=key, value=self._mask_value(value), inline=False)
        await ctx.send(embed=embed)
        self.logger.info("Versión cargada y mostrada", extra={"cred_name": name, "version": version, "keys": list(values.keys())})

    @keys.command(name="showversion")
    async def keys_showversion(self, ctx, name: str, version: int):
        """Envía por DM una versión específica sin enmascarar (requiere Manage Server)."""
        if ctx.guild is not None and not getattr(ctx.author.guild_permissions, "manage_guild", False):
            await ctx.send("⛔ No tienes permisos para usar este comando. Se requiere permiso de 'Gestionar servidor'.")
            return
        values = self.load_credential_version_use_case.execute(name, version)
        if not values:
            await ctx.send(f"No se encontró la versión {version} de '{name}'.")
            return
        lines = [f"{k}: {v}" for k, v in values.items()]
        content = f"Credenciales de {name} (v{version}):\n" + "\n".join(lines)
        try:
            await ctx.author.send(content)
            await ctx.send("✅ Credenciales (versión) enviadas por DM. Revisa tu bandeja de entrada.")
        except discord.Forbidden:
            await ctx.send("⛔ No pude enviarte DM. Activa los mensajes directos para este servidor e inténtalo de nuevo.")
        
    @keys.command(name="update")
    async def keys_update(self, ctx, name: str):
        """Inicia el proceso para actualizar credenciales (nueva versión)."""
        # Debe existir previamente
        storage_name = self._storage_key(name, getattr(ctx.guild, "id", None))
        existing = self.load_credential_use_case.execute(storage_name)
        if not existing:
            await ctx.send(f"No existen credenciales para '{name}'. Usa `/keys add {name}` primero.")
            return
        self.logger.info("Inicio de actualización de credenciales", extra={"cred_name": name, "user_id": ctx.author.id})
        self.adding_credentials[ctx.author.id] = {
            "name": name,
            "values": {},
            "in_progress": True,
            "guild_id": getattr(ctx.guild, "id", None),
            "is_update": True,
        }
        await ctx.send(
            f"Actualizando credenciales para '{name}'. Envía por DM líneas `variable: valor` y escribe `listo` para guardar como nueva versión."
        )
        try:
            await ctx.author.send(
                f"Actualizando credenciales para '{name}'. Envía cada credencial en formato `variable: valor`."
            )
        except Exception:
            pass
        
    @keys.command(name="add")
    async def keys_add(self, ctx, name: str):
        """Inicia el proceso para añadir nuevas credenciales."""
        await self._start_add_credential(ctx, name)
    
    async def _list_credentials(self, ctx):
        """Lista todas las credenciales disponibles."""
        self.logger.info("Solicitando lista de credenciales", extra={"user_id": ctx.author.id, "guild_id": getattr(ctx.guild, "id", None)})
        credentials = self.list_credentials_use_case.execute()
        # Filtrar por servidor y mostrar nombres lógicos
        current_guild_id = getattr(ctx.guild, "id", None)
        filtered = []
        for stored in credentials:
            gid, logical = self._from_storage_key(stored)
            if gid == current_guild_id:
                filtered.append(logical)
        
        if not filtered:
            self.logger.info("No hay credenciales registradas")
            embed = discord.Embed(
                title="No hay keys disponibles",
                description="No hay credenciales almacenadas en el sistema.",
                color=discord.Color.red()
            )
            embed.add_field(
                name="¿Cómo añadir credenciales?", 
                value="Usa `/keys add [nombre]` para añadir nuevas credenciales", 
                inline=False
            )
            await ctx.send(embed=embed)
            return
        
        embed = discord.Embed(
            title="Servicios con credenciales",
            description="Estos son los servicios para los que tienes credenciales guardadas:",
            color=discord.Color.blue()
        )
        
        for cred in filtered:
            embed.add_field(name=cred, value=f"Usa `/keys load {cred}` para ver las credenciales", inline=False)
        
        self.logger.info("Credenciales listadas", extra={"count": len(filtered), "names": filtered})
        await ctx.send(embed=embed)
    
    async def _load_credential(self, ctx, name: str):
        """Carga y muestra las credenciales de un servicio."""
        self.logger.info("Cargando credencial", extra={"cred_name": name, "user_id": ctx.author.id})
        storage_name = self._storage_key(name, getattr(ctx.guild, "id", None))
        values = self.load_credential_use_case.execute(storage_name)
        
        if not values:
            self.logger.warning("Credencial no encontrada", extra={"cred_name": name})
            await ctx.send(f"No se encontraron credenciales para '{name}'.")
            return
        
        # Ejemplos predefinidos para servicios específicos
        if name.lower() == "openai":
            embed = discord.Embed(
                title=f"Credenciales de {name}",
                color=discord.Color.green()
            )
            for key, value in values.items():
                embed.add_field(name=key, value=self._mask_value(value), inline=False)
            await ctx.send(embed=embed)
            self.logger.info("Credencial cargada y mostrada", extra={"cred_name": name, "keys": list(values.keys())})
        
        elif name.lower() == "coolify":
            embed = discord.Embed(
                title=f"Credenciales de {name}",
                color=discord.Color.purple()
            )
            embed.add_field(name="URL", value="https://dashboard.nxgen.dev/", inline=False)
            for key, value in values.items():
                if key != "url":  # URL ya se mostró arriba
                    embed.add_field(name=key, value=self._mask_value(value), inline=False)
            await ctx.send(embed=embed)
            self.logger.info("Credencial cargada y mostrada", extra={"cred_name": name, "keys": list(values.keys())})
        
        else:
            # Para otros servicios, mostrar todas las credenciales
            embed = discord.Embed(
                title=f"Credenciales de {name}",
                color=discord.Color.blue()
            )
            for key, value in values.items():
                embed.add_field(name=key, value=self._mask_value(value), inline=False)
            await ctx.send(embed=embed)
            self.logger.info("Credencial cargada y mostrada", extra={"cred_name": name, "keys": list(values.keys())})

    async def _show_credential(self, ctx, name: str):
        """Envía por DM las credenciales sin enmascarar."""
        self.logger.info("Mostrando credencial por DM", extra={"cred_name": name, "user_id": ctx.author.id})
        values = self.load_credential_use_case.execute(name)
        if not values:
            self.logger.warning("Credencial no encontrada", extra={"cred_name": name})
            await ctx.send(f"No se encontraron credenciales para '{name}'.")
            return
        # Construir texto plano con claves y valores
        lines = [f"{k}: {v}" for k, v in values.items()]
        content = f"Credenciales de {name}:\n" + "\n".join(lines)
        try:
            await ctx.author.send(content)
            await ctx.send("✅ Credenciales enviadas por DM. Revisa tu bandeja de entrada. Si no ves el mensaje, habilita los DMs para este servidor.")
        except discord.Forbidden:
            await ctx.send("⛔ No pude enviarte DM. Activa los mensajes directos para este servidor e inténtalo de nuevo.")
            self.logger.warning("No se pudo enviar DM en show (Forbidden)", extra={"user_id": ctx.author.id})
        except Exception as e:
            self.logger.error("Error enviando DM en show", extra={"user_id": ctx.author.id, "error": str(e)})
        
    
    async def _start_add_credential(self, ctx, name: str):
        """Inicia el proceso para añadir nuevas credenciales."""
        # Verificar si ya existe
        self.logger.info("Inicio de alta de credenciales", extra={"cred_name": name, "user_id": ctx.author.id})
        storage_name = self._storage_key(name, getattr(ctx.guild, "id", None))
        existing = self.load_credential_use_case.execute(storage_name)
        if existing:
            self.logger.warning("Intento de crear credencial existente", extra={"cred_name": name})
            await ctx.send(
                f"Ya existen credenciales para '{name}'. Usa otro nombre o elimina las existentes primero."
            )
            return
        
        # Iniciar proceso de añadir credenciales
        self.adding_credentials[ctx.author.id] = {
            "name": name,
            "values": {},
            "in_progress": True,
            "guild_id": getattr(ctx.guild, "id", None),
        }
        
        await ctx.send(
            f"Añadiendo credenciales para '{name}'. Por favor, envía cada credencial en formato `variable: valor` "
            f"(una por línea) por mensaje directo. Cuando termines, escribe `listo`."
        )
        
        # Enviar mensaje directo al usuario
        try:
            await ctx.author.send(f"Añadiendo credenciales para '{name}'. Envía cada credencial en formato `variable: valor`.")
            self.logger.info("DM de inicio enviado", extra={"cred_name": name, "user_id": ctx.author.id})
        except discord.Forbidden:
            self.logger.warning("No se pudo enviar DM (Forbidden)", extra={"user_id": ctx.author.id})
            await ctx.send(
                "No pude enviarte un mensaje directo. Activa los DMs para este servidor o envíame un DM manualmente y repite el comando."
            )
        except Exception as e:
            self.logger.error("Error enviando DM de inicio", extra={"user_id": ctx.author.id, "error": str(e)})
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Escucha mensajes para el proceso de añadir credenciales."""
        # Ignorar mensajes del bot
        if message.author.bot:
            return
        
        # Verificar si el usuario está en proceso de añadir credenciales
        user_data = self.adding_credentials.get(message.author.id)
        if not user_data or not user_data.get("in_progress"):
            # Diagnóstico: mensaje ignorado si no hay flujo activo
            if isinstance(message.channel, discord.DMChannel):
                self.logger.debug(
                    "DM recibido sin flujo activo; ignorando",
                    extra={"user_id": message.author.id}
                )
            return
        
        # Procesar mensaje en canal privado o recordar en canal público
        if isinstance(message.channel, discord.DMChannel):
            self.logger.debug("DM recibido para alta", extra={"user_id": message.author.id})
            content = message.content.strip()
            
            # Finalizar proceso
            if content.lower() == "listo":
                name = user_data["name"]
                values = user_data["values"]
                guild_id = user_data.get("guild_id")
                
                if not values:
                    self.logger.info("Proceso de alta cancelado por falta de datos", extra={"user_id": message.author.id, "cred_name": name})
                    await message.channel.send("No has añadido ninguna credencial. Proceso cancelado.")
                    del self.adding_credentials[message.author.id]
                    return
                
                # Guardar credenciales (alta o actualización)
                self.logger.info("Guardando credencial", extra={"cred_name": name, "keys_count": len(values)})
                storage_name = self._storage_key(name, guild_id)
                if user_data.get("is_update"):
                    self.update_credential_use_case.execute(storage_name, values)
                else:
                    self.add_credential_use_case.execute(storage_name, values)
                
                await message.channel.send(f"Credenciales para '{name}' guardadas correctamente.")
                self.logger.info("Credencial guardada", extra={"cred_name": name, "keys": list(values.keys())})
                del self.adding_credentials[message.author.id]
                return
            
            # Procesar credencial
            if ":" in content:
                key, value = content.split(":", 1)
                key = key.strip()
                value = value.strip()
                
                if key and value:
                    user_data["values"][key] = value
                    self.logger.debug("Clave añadida al buffer de alta", extra={"key": key, "cred_name": user_data.get("name")})
                    await message.channel.send(f"Credencial '{key}' añadida. Envía otra o escribe `listo` para terminar.")
                else:
                    await message.channel.send("Formato incorrecto. Usa `variable: valor`.")
            else:
                await message.channel.send("Formato incorrecto. Usa `variable: valor`.")
        else:
            # Mensaje en un canal de servidor durante el flujo de alta: recordar usar DM
            try:
                await message.channel.send(
                    "Estoy esperando tus credenciales por DM. Por favor, respóndeme por mensaje directo con `variable: valor` y al final envía `listo`."
                )
                self.logger.debug("Recordatorio en canal público enviado", extra={"user_id": message.author.id})
            except Exception:
                self.logger.debug("No se pudo enviar recordatorio en canal público", extra={"user_id": message.author.id})