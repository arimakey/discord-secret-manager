from typing import Dict, List, Optional

from src.domain.entities.credential import Credential
from src.domain.services.credential_service import CredentialService


class ListCredentialsUseCase:
    """Caso de uso para listar todas las credenciales disponibles."""
    
    def __init__(self, credential_service: CredentialService):
        self.credential_service = credential_service
    
    def execute(self) -> List[str]:
        """Ejecuta el caso de uso."""
        return self.credential_service.list_credentials()


class LoadCredentialUseCase:
    """Caso de uso para cargar una credencial por su nombre."""
    
    def __init__(self, credential_service: CredentialService):
        self.credential_service = credential_service
    
    def execute(self, name: str) -> Optional[Dict[str, str]]:
        """Ejecuta el caso de uso."""
        credential = self.credential_service.get_credential(name)
        if credential:
            return credential.values
        return None


class AddCredentialUseCase:
    """Caso de uso para añadir una nueva credencial."""
    
    def __init__(self, credential_service: CredentialService):
        self.credential_service = credential_service
    
    def execute(self, name: str, values: Dict[str, str]) -> Credential:
        """Ejecuta el caso de uso."""
        return self.credential_service.add_credential(name, values)


class UpdateCredentialUseCase:
    """Caso de uso para actualizar una credencial (crea nueva versión)."""

    def __init__(self, credential_service: CredentialService):
        self.credential_service = credential_service

    def execute(self, name: str, values: Dict[str, str]) -> Credential:
        return self.credential_service.update_credential(name, values)


class ListVersionsUseCase:
    """Caso de uso para listar versiones de una credencial."""

    def __init__(self, credential_service: CredentialService):
        self.credential_service = credential_service

    def execute(self, name: str) -> List[int]:
        return self.credential_service.list_versions(name)


class LoadCredentialVersionUseCase:
    """Caso de uso para cargar una versión específica de una credencial."""

    def __init__(self, credential_service: CredentialService):
        self.credential_service = credential_service

    def execute(self, name: str, version: int) -> Optional[Dict[str, str]]:
        cred = self.credential_service.get_credential_version(name, version)
        if cred:
            return cred.values
        return None