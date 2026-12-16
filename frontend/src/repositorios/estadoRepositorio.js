import { peticion } from "./clienteHttp.js";

export const cambiar = (id, estado, token) =>
  peticion(`/cocina/pedidos/${id}/estado`, { metodo: "PATCH", cuerpo: { estado }, token });
