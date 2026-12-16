import * as loginRepositorio from "../repositorios/loginRepositorio.js";

// El token de acceso vive solo en memoria. El de refresco va en sessionStorage:
// permite recargar la pagina y se pierde al cerrar la pestana.
const CLAVE_REFRESCO = "refresh_token";
export const ANTICIPO_MS = 30_000; // se renueva 30 s antes de que venza

export function aSesion(respuesta) {
  if (respuesta.refresh_token) sessionStorage.setItem(CLAVE_REFRESCO, respuesta.refresh_token);
  return {
    usuario: respuesta.usuario,
    accessToken: respuesta.access_token,
    vence: Date.now() + respuesta.expires_in * 1000,
  };
}

export const ingresarConClave = async (email, password) => aSesion(await loginRepositorio.login(email, password));

export const ingresarConCodigo = async (codigo) => aSesion(await loginRepositorio.canjearCodigo(codigo));

// Pide un nuevo token de acceso con el de refresco. Devuelve null si no hay sesion guardada.
export async function renovarSesion() {
  const refresco = sessionStorage.getItem(CLAVE_REFRESCO);
  return refresco ? aSesion(await loginRepositorio.refrescar(refresco)) : null;
}

export const olvidarSesion = () => sessionStorage.removeItem(CLAVE_REFRESCO);

export const urlProveedor = loginRepositorio.urlOauth;
