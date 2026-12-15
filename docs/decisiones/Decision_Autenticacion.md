# Decisión: autenticación compartida

## Contexto

El enunciado pide ingresar con usuario y contraseña, Google y GitHub, y que con cualquiera
de los tres métodos un solo inicio de sesión sirva para Django y Flask: el mismo token, los
mismos usuarios y los mismos roles. Ocultar un botón en la interfaz no cuenta como
autorización, así que cada servidor debe validar el rol.

