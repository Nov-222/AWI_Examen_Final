const EMAIL_VALIDO = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function validarIngreso({ email, password }) {
  const errores = {};
  if (!EMAIL_VALIDO.test(email.trim())) errores.email = "Escribe un correo válido.";
  if (!password) errores.password = "Escribe tu contraseña.";
  return errores;
}
