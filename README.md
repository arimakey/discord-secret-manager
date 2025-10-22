# Bot de Discord para Gestión de Credenciales (con Versionado)

Este bot permite almacenar, actualizar y versionar credenciales de servicios. Incluye comandos para listar, ver enmascarado, ver versiones, y enviar credenciales completas por DM. Sigue una arquitectura limpia por capas (Dominio / Aplicación / Infraestructura).

## Stack y requisitos

- **Python** 3.10+
- **SQLite** local (`credentials.db`) gestionado con SQLAlchemy
- **Discord Bot Token** en `.env`

## Configuración

1) Crea `.env` en la raíz del proyecto:

```
DISCORD_TOKEN=tu_token_de_discord
```

2) Crea y activa un entorno virtual, e instala dependencias:

```
pip install -r requirements.txt
```

3) Inicia el bot:

```
python main.py
```

Al iniciar, se crean/actualizan automáticamente las tablas, incluyendo `credential_versions` para el versionado.

## Flujo de uso

- Los valores de credenciales se envían por **DM** en formato `variable: valor`.
- Para finalizar el ingreso, envía `listo` por DM.
- En los canales del servidor, el bot muestra valores **enmascarados**. Para verlos completos, usa `/keys show` (te envía un DM; requiere permisos).

## Comandos disponibles

- **`/keys list`**: Lista los nombres de servicios con credenciales.
- **`/keys add <nombre>`**: Inicia alta. El bot pedirá valores por DM (`variable: valor`), termina con `listo`.
- **`/keys load <nombre>`**: Muestra credenciales enmascaradas en el canal.
- **`/keys show <nombre>`**: Envía por DM las credenciales sin enmascarar. Requiere permiso `Manage Server`.
- **`/keys update <nombre>`**: Inicia actualización (crea una nueva versión). Flujo por DM y `listo`.
- **`/keys versions <nombre>`**: Lista versiones disponibles (descendentes).
- **`/keys loadversion <nombre> <version>`**: Muestra enmascarado una versión específica.
- **`/keys showversion <nombre> <version>`**: Envía por DM una versión específica sin enmascarar. Requiere `Manage Server`.

## Seguridad

- Los valores nunca se registran en logs. Solo se registran metadatos (nombres de claves, conteos).
- `/keys load` y `loadversion` enmascaran valores (muestran solo extremos).
- `/keys show` y `showversion` envían valores completos solo por **DM** y validan permiso `Manage Server` cuando se ejecutan en un servidor.

## Troubleshooting

- Si el bot no puede enviarte DMs, habilita “Permitir mensajes directos de los miembros del servidor” en la configuración de privacidad del servidor.
- Si respondes en el canal del servidor durante un alta/actualización, el bot te recordará contestar por DM.

## Estructura

- `src/domain/`: entidades, repositorios (interfaces), servicios de dominio.
- `src/application/`: casos de uso y comandos (`commands/credential_commands.py`).
- `src/infrastructure/`: SQLAlchemy y bot de Discord.

## Notas de versionado

- Cada alta/actualización crea una nueva entrada en `credential_versions` con un número incremental.
- Puedes consultar y cargar versiones anteriores con los comandos `versions`, `loadversion`, `showversion`.

## Licencia

MIT