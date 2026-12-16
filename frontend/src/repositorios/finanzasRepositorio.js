import { peticion } from "./clienteHttp.js";

// Flask (solo lectura): nginx envía /api/finanzas/ a su servidor.
export const listarPedidos = (parametros, token) => peticion(`/finanzas/pedidos?${new URLSearchParams(parametros)}`, { token });
