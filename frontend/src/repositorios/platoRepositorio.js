import { peticion } from "./clienteHttp.js";

export const listar = (parametros, token) => peticion(`/cocina/platos?${new URLSearchParams(parametros)}`, { token });

export const cambiar = (id, habilitado, token) =>
  peticion(`/cocina/platos/${id}`, { metodo: "PATCH", cuerpo: { habilitado }, token });
