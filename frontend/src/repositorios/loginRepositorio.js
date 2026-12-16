import { peticion } from "./clienteHttp.js";

export const login = (email, password) =>
  peticion("/auth/login", { metodo: "POST", cuerpo: { email, password } });

export const refrescar = (refresh_token) =>
  peticion("/auth/refresh", { metodo: "POST", cuerpo: { refresh_token } });

export const canjearCodigo = (codigo) =>
  peticion("/auth/canjear-codigo", { metodo: "POST", cuerpo: { codigo } });

// Google y GitHub se abren navegando, no con fetch.
export const urlOauth = (proveedor) => `/api/auth/oauth/${proveedor}/login`;
