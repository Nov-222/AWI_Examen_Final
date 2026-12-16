import { peticion } from "./clienteHttp.js";

export const listar = (parametros, token) => peticion(`/mis-pedidos?${new URLSearchParams(parametros)}`, { token });

export const ver = (id, token) => peticion(`/mis-pedidos/${id}`, { token });
