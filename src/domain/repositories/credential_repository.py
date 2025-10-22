from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.entities.credential import Credential


class CredentialRepository(ABC):
    """Interfaz para el repositorio de credenciales."""
    
    @abstractmethod
    def save(self, credential: Credential) -> Credential:
        """Guarda una credencial en el repositorio."""
        pass
    
    @abstractmethod
    def find_by_name(self, name: str) -> Optional[Credential]:
        """Busca una credencial por su nombre."""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Credential]:
        """Obtiene todas las credenciales."""
        pass

    @abstractmethod
    def list_versions(self, name: str) -> List[int]:
        """Lista números de versión disponibles para una credencial."""
        pass

    @abstractmethod
    def find_by_name_and_version(self, name: str, version: int) -> Optional[Credential]:
        """Obtiene una versión específica de una credencial."""
        pass