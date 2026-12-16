import { peticion } from "./clienteHttp.js";

export const registrar = (datos) => peticion("/auth/registro", { metodo: "POST", cuerpo: datos });

export const completarPerfil = (datos, token) =>
  peticion("/cuenta/perfil", { metodo: "PATCH", cuerpo: datos, token });
