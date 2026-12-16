// El carrito vive en el navegador (HU-05). Se guarda por usuario en sessionStorage:
// sobrevive a recargar la página y se borra al cerrar sesión o la pestaña.
const clave = (usuarioId) => `carrito:${usuarioId}`;

export function leer(usuarioId) {
  try {
    return JSON.parse(sessionStorage.getItem(clave(usuarioId)));
  } catch {
    return null;
  }
}

export function guardar(usuarioId, carrito) {
  try {
    sessionStorage.setItem(clave(usuarioId), JSON.stringify(carrito));
  } catch {
    // Sin almacenamiento disponible, el carrito dura mientras la página esté abierta.
  }
}
