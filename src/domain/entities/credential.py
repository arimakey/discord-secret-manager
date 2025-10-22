from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class Credential:
    """Entidad que representa una credencial almacenada."""
    id: Optional[int]
    name: str
    values: Dict[str, str]

    def __post_init__(self):
        if self.id is None:
            self.id = 0  # Será asignado por la base de datos