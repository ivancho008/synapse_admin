# app/models/__init__.py

from .usuario import Usuario
from .sala import Sala
from .tarea import Tarea
from .usuario_sala import UsuarioSala
from ..extensions import db  # use shared extensions to avoid circular imports
