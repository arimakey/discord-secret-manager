from typing import List, Optional
import logging
import json
from sqlalchemy.orm import Session

from src.domain.entities.credential import Credential
from src.domain.repositories.credential_repository import CredentialRepository
from src.infrastructure.persistence.models import CredentialModel, CredentialVersionModel
from src.infrastructure.persistence.database import SessionLocal


class PostgreSQLCredentialRepository(CredentialRepository):
    """Implementación del repositorio de credenciales con PostgreSQL."""
    
    def __init__(self):
        self.db = SessionLocal()
        self.logger = logging.getLogger(__name__)
    
    def save(self, credential: Credential) -> Credential:
        """Guarda una credencial en la base de datos."""
        self.logger.info("Persistiendo credencial", extra={"cred_name": credential.name})
        db_credential = CredentialModel.from_entity(credential)
        try:
            # Si ya existe, actualizar
            existing = self.db.query(CredentialModel).filter(CredentialModel.name == credential.name).first()
            if existing:
                existing.values = db_credential.values
                self.db.commit()
                # Crear nueva versión
                current_version = self._next_version(credential.name)
                version_row = CredentialVersionModel.from_entity(existing.to_entity(), current_version)
                self.db.add(version_row)
                self.db.commit()
                self.logger.info("Credencial actualizada", extra={"cred_name": credential.name, "version": current_version})
                return existing.to_entity()
            
            # Si no existe, crear nuevo
            self.db.add(db_credential)
            self.db.commit()
            self.db.refresh(db_credential)
            # Primera versión
            current_version = self._next_version(credential.name)
            version_row = CredentialVersionModel.from_entity(db_credential.to_entity(), current_version)
            self.db.add(version_row)
            self.db.commit()
            self.logger.info("Credencial creada", extra={"cred_name": credential.name, "version": current_version})
            return db_credential.to_entity()
        except Exception as e:
            self.db.rollback()
            self.logger.error("Error al guardar credencial", extra={"cred_name": credential.name, "error": str(e)})
            raise
    
    def find_by_name(self, name: str) -> Optional[Credential]:
        """Busca una credencial por su nombre."""
        self.logger.debug("Buscando credencial por nombre", extra={"cred_name": name})
        db_credential = self.db.query(CredentialModel).filter(CredentialModel.name == name).first()
        if db_credential:
            try:
                parsed = json.loads(db_credential.values) if db_credential.values else {}
                keys = list(parsed.keys()) if isinstance(parsed, dict) else []
            except Exception:
                keys = []
            self.logger.info("Credencial encontrada", extra={"cred_name": name, "keys": keys})
            return db_credential.to_entity()
        self.logger.info("Credencial no encontrada", extra={"cred_name": name})
        return None
    
    def find_all(self) -> List[Credential]:
        """Obtiene todas las credenciales."""
        self.logger.debug("Listando todas las credenciales")
        db_credentials = self.db.query(CredentialModel).all()
        result = [cred.to_entity() for cred in db_credentials]
        self.logger.info("Credenciales recuperadas", extra={"count": len(result), "names": [c.name for c in result]})
        return result

    # Versioning helpers
    def _next_version(self, name: str) -> int:
        last = (
            self.db.query(CredentialVersionModel)
            .filter(CredentialVersionModel.name == name)
            .order_by(CredentialVersionModel.version.desc())
            .first()
        )
        return (last.version + 1) if last else 1

    def list_versions(self, name: str) -> List[int]:
        rows = (
            self.db.query(CredentialVersionModel.version)
            .filter(CredentialVersionModel.name == name)
            .order_by(CredentialVersionModel.version.desc())
            .all()
        )
        versions = [v for (v,) in rows]
        self.logger.info("Versiones listadas", extra={"cred_name": name, "versions": versions})
        return versions

    def find_by_name_and_version(self, name: str, version: int) -> Optional[Credential]:
        row = (
            self.db.query(CredentialVersionModel)
            .filter(CredentialVersionModel.name == name, CredentialVersionModel.version == version)
            .first()
        )
        if row:
            try:
                parsed = json.loads(row.values) if row.values else {}
                keys = list(parsed.keys()) if isinstance(parsed, dict) else []
            except Exception:
                keys = []
            self.logger.info("Versión encontrada", extra={"cred_name": name, "version": version, "keys": keys})
            return row.to_entity()
        self.logger.info("Versión no encontrada", extra={"cred_name": name, "version": version})
        return None