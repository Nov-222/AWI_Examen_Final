# Decisión: autenticación compartida

## Contexto

El enunciado pide ingresar con usuario y contraseña, Google y GitHub, y que con cualquiera
de los tres métodos un solo inicio de sesión sirva para Django y Flask: el mismo token, los
mismos usuarios y los mismos roles. Ocultar un botón en la interfaz no cuenta como
autorización, así que cada servidor debe validar el rol.

## Decisión

Django autentica a los usuarios por cualquiera de los tres métodos y emite un token JWT de
corta duración, firmado con HS256. Flask solo lo verifica.

El token contiene:

| Campo | Contenido |
|---|---|
| `sub` | Identificador del usuario, como texto |
| `username` | Nombre de usuario |
| `roles` | Lista de roles, porque el administrador tiene varios |
| `iat` y `exp` | Emisión y vencimiento |
| `iss` | Emisor |

Los permisos no viajan en el token: cada servidor los deduce de los roles.

- Django y Flask comparten `JWT_SECRET_KEY` y `JWT_ISSUER`, definidos en variables de
  entorno y fuera del repositorio.
- Al verificar, se indica una lista blanca de algoritmos (`algorithms=[HS256]`), para que un
  token no pueda imponer su propio algoritmo, como `none`.
- Token ausente, inválido o vencido: 401. Rol sin permiso: 403.
- Con Google y GitHub, Django recibe el código de autorización, obtiene el correo verificado
  y vincula la cuenta con la tabla `identidad`. Devuelve a React un código de un solo uso que
  se canjea por el token, para que el token no aparezca en la dirección del navegador.
- El token de acceso dura pocos minutos y se renueva con un token de refresco.