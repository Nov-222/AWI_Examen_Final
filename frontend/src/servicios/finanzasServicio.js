import * as finanzasRepositorio from "../repositorios/finanzasRepositorio.js";

export const TAMANO_PAGINA = 20;

// Arma los parámetros según el filtro de fechas elegido. El servidor valida el formato y el rango.
export function verHistorialGeneral({ modo, fecha, desde, hasta, estado, orden, pagina }, token) {
  const parametros = { ordering: orden, page: pagina, page_size: TAMANO_PAGINA };
  if (modo === "dia" && fecha) parametros.fecha = fecha;
  if (modo === "rango") {
    if (desde) parametros.desde = desde;
    if (hasta) parametros.hasta = hasta;
  }
  if (estado) parametros.estado = estado;
  return finanzasRepositorio.listarPedidos(parametros, token);
}
