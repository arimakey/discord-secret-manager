import json
from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from src.infrastructure.persistence.database import Base


class CredentialModel(Base):
    """Modelo de la tabla de credenciales en la base de datos."""
    
    __tablename__ = "credentials"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    values = Column(Text)  # Almacenamos los valores como JSON
    
    def to_entity(self):
        """Convierte el modelo a una entidad de dominio."""
        from src.domain.entities.credential import Credential
        return Credential(
            id=self.id,
            name=self.name,
            values=json.loads(self.values)
        )
    
    @classmethod
    def from_entity(cls, credential):
        """Crea un modelo a partir de una entidad de dominio."""
        return cls(
            id=credential.id if credential.id != 0 else None,
            name=credential.name,
            values=json.dumps(credential.values)
        )


class CredentialVersionModel(Base):
    """Modelo para versiones históricas de credenciales."""
    __tablename__ = "credential_versions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    version = Column(Integer, index=True)
    values = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def to_entity(self):
        from src.domain.entities.credential import Credential
        return Credential(
            id=self.id,
            name=self.name,
            values=json.loads(self.values)
        )

    @classmethod
    def from_entity(cls, credential, version: int):
        return cls(
            name=credential.name,
            version=version,
            values=json.dumps(credential.values)
        )