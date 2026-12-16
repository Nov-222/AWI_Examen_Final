"""Un archivo por tema. Las tablas las crea db/init/02-schema.sql (managed = False): no hay migraciones.
Al agregar un archivo de modelos, importalo aqui para que Django lo registre."""
from .usuario import Identidad, Rol, Usuario, UsuarioRol  # noqa: F401
from .sesion import CodigoOAuth, TokenRefresco  # noqa: F401
from .menu import Configuracion, DisponibilidadDiaria, Plato
from .pedido import DetallePedido, Pedido  # noqa: F401
from .auditoria import Auditoria  # noqa: F401
