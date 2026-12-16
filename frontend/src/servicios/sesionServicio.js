import * as sesionRepositorio from "../repositorios/sesionRepositorio.js";

export const verCuenta = async (token) => (await sesionRepositorio.verCuenta(token)).usuario;

export async function cerrarSesion() {
  const refresco = sessionStorage.getItem("refresh_token");
  try {
    if (refresco) await sesionRepositorio.cerrarSesion(refresco);
  } catch {
    // Sin conexión o token ya vencido: igual se borra todo en este navegador.
  }
  sessionStorage.clear();
  // Si el navegador restaura la página anterior con "atrás", se recarga para que no muestre datos.
  window.addEventListener("pageshow", (e) => e.persisted && window.location.reload());
  // Cargar de nuevo borra el token de acceso, el estado y la caché en memoria de la aplicación.
  window.location.replace("/ingreso");
}
