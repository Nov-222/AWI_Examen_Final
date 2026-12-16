import { peticion } from "./clienteHttp.js";

export const tablero = (token) => peticion("/cocina/pedidos", { token });

export const detalle = (id, token) => peticion(`/cocina/pedidos/${id}`, { token });
