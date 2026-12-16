import { peticion } from "./clienteHttp.js";

export const verCuenta = (token) => peticion("/cuenta", { token });

export const cerrarSesion = (refresh_token) =>
  peticion("/auth/logout", { metodo: "POST", cuerpo: { refresh_token } });
