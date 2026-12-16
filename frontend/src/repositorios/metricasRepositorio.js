import { peticion } from "./clienteHttp.js";

// Flask (solo lectura): nginx envía /api/finanzas/ a su servidor.
export const obtenerMetricas = (parametros, token) => peticion(`/finanzas/metricas?${new URLSearchParams(parametros)}`, { token });
