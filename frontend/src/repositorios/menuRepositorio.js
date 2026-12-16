import { peticion } from "./clienteHttp.js";

export const listar = (parametros, token) => peticion(`/menu?${new URLSearchParams(parametros)}`, { token });
