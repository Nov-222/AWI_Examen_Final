// El servidor repite estas comprobaciones; aqui solo se muestran antes de enviar (CC-4).
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const TELEFONO = /^[67]\d{7}$/; // 8 digitos que empiezan con 6 o 7
const CLAVE_MINIMA = 8;

const vacio = (valor) => !valor || !valor.trim();
const telefonoValido = (valor) => TELEFONO.test(valor.replace(/[\s-]/g, ""));

export function validarRegistro(d) {
  const errores = {};
  if (vacio(d.nombre)) errores.nombre = "Escribe tu nombre.";
  if (vacio(d.apellido_paterno)) errores.apellido_paterno = "Escribe tu apellido paterno.";
  if (!EMAIL.test(d.email.trim())) errores.email = "Escribe un correo válido.";
  if (vacio(d.telefono)) errores.telefono = "Escribe tu teléfono.";
  else if (!telefonoValido(d.telefono)) errores.telefono = "Escribe 8 dígitos que empiecen con 6 o 7.";
  if (d.password.length < CLAVE_MINIMA) errores.password = `La contraseña debe tener al menos ${CLAVE_MINIMA} caracteres.`;
  return errores;
}

export function validarPerfil(d, pedirApellido) {
  const errores = {};
  if (vacio(d.telefono)) errores.telefono = "Escribe tu teléfono.";
  else if (!telefonoValido(d.telefono)) errores.telefono = "Escribe 8 dígitos que empiecen con 6 o 7.";
  if (pedirApellido && vacio(d.apellido_paterno)) errores.apellido_paterno = "Escribe tu apellido paterno.";
  return errores;
}
