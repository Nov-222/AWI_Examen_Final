import { peticion } from "./clienteHttp.js";

export const ver = (token) => peticion("/cocina/local", { token });

export const abrir = (habilitar, token) => peticion("/cocina/local/abrir", { metodo: "POST", cuerpo: { habilitar }, token });

export const cerrar = (token) => peticion("/cocina/local/cerrar", { metodo: "POST", token });
