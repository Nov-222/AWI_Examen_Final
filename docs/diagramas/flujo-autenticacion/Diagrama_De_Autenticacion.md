# Flujo de autenticación

![Flujo de autenticación](Diagrama_De_Autenticacion.png)

El código del diagrama está en [Diagrama_De_Autenticacion.puml](Diagrama_De_Autenticacion.puml).

Existe un solo inicio de sesión. Con cualquiera de los tres métodos, Django entrega el
mismo tipo de token, válido para Django y para Flask.

## Métodos de ingreso

| Método | Cómo se comprueba la identidad | Resultado |
|---|---|---|
| Usuario y contraseña | Django compara la contraseña con el hash guardado y revisa que el usuario esté activo | Token, o error 401 |
| Google | Google autentica al usuario y Django recibe su identificador y correo verificado | Código de un solo uso, que React canjea por el token |
| GitHub | GitHub autentica al usuario y Django pide su correo verificado con el permiso `user:email` | Código de un solo uso, que React canjea por el token |

## Uso del token

- El token contiene el usuario y sus roles.
- Django lo firma; Flask solo verifica la firma.
- Cada servidor comprueba el rol en cada petición.
- Un token ausente o inválido devuelve **401**; un rol sin permiso devuelve **403**.

## Cuentas

- Quien ingresa por primera vez con Google o GitHub se registra como **cliente** y completa su
  perfil antes de usar el sistema.
- Las cuentas de Cocina y Finanzas las crea el administrador, y se vinculan por el correo
  verificado.
- La tabla `identidad` relaciona las cuentas de Google y GitHub con un mismo usuario, para
  no duplicarlo.
- Google y GitHub normalmente no entregan el teléfono. Tras el primer ingreso con alguno de
  ellos, un paso de completar perfil lo solicita, porque el campo `telefono` es obligatorio.

## Decisiones

- **Código de un solo uso:** evita que el token aparezca en la dirección del navegador y
  quede en el historial.
- **Verificación en ambos servidores:** ocultar un botón en la interfaz no es autorización.