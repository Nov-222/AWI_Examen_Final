import { peticion } from "./clienteHttp.js";

export const listar = (parametros, token) => peticion(`/cocina/porciones?${new URLSearchParams(parametros)}`, { token });

export const registrar = (platoId, totales, token) =>
  peticion(`/cocina/porciones/${platoId}`, { metodo: "PATCH", cuerpo: { porciones_totales: totales }, token });
