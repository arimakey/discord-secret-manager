from typing import Dict, List, Optional

from src.domain.entities.credential import Credential
from src.domain.repositories.credential_repository import CredentialRepository


class CredentialService:
    """Servicio para gestionar las credenciales."""
    
    def __init__(self, credential_repository: CredentialRepository):
        self.credential_repository = credential_repository
    
    def add_credential(self, name: str, values: Dict[str, str]) -> Credential:
        """Añade una nueva credencial."""
        credential = Credential(id=None, name=name, values=values)
        return self.credential_repository.save(credential)
    
    def update_credential(self, name: str, values: Dict[str, str]) -> Credential:
        """Actualiza una credencial existente creando nueva versión."""
        return self.add_credential(name, values)

    def get_credential(self, name: str) -> Optional[Credential]:
        """Obtiene una credencial por su nombre."""
        return self.credential_repository.find_by_name(name)
    
    def list_credentials(self) -> List[str]:
        """Lista los nombres de todas las credenciales disponibles."""
        credentials = self.credential_repository.find_all()
        return [credential.name for credential in credentials]

    def list_versions(self, name: str) -> List[int]:
        """Lista versiones disponibles para una credencial."""
        return self.credential_repository.list_versions(name)

    def get_credential_version(self, name: str, version: int) -> Optional[Credential]:
        """Obtiene una versión específica de una credencial."""
        return self.credential_repository.find_by_name_and_version(name, version)