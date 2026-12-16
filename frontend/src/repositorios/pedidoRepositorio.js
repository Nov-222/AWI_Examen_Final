import { peticion } from "./clienteHttp.js";

export const crear = (pedido, token) => peticion("/pedidos", { metodo: "POST", cuerpo: pedido, token });
