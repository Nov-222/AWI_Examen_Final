"""Datos del usuario que viajan al cliente y cuando se considera completo su perfil."""


def perfil_completo(usuario):
    # Quien entra por Google o GitHub nace con telefono vacio (y a veces sin apellido): lo completa en HU-02.
    return bool(usuario.telefono) and bool(usuario.apellido_paterno)


def datos_usuario(usuario, roles):
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "apellido_paterno": usuario.apellido_paterno,
        "email": usuario.email,
        "roles": roles,
        "perfil_completo": perfil_completo(usuario),
    }
