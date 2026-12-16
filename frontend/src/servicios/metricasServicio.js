import * as metricasRepositorio from "../repositorios/metricasRepositorio.js";

// Arma los parámetros según el filtro de fechas elegido. El servidor valida el formato y el rango.
export function verMetricas({ modo, fecha, desde, hasta }, token) {
  const parametros = {};
  if (modo === "dia" && fecha) parametros.fecha = fecha;
  if (modo === "rango") {
    if (desde) parametros.desde = desde;
    if (hasta) parametros.hasta = hasta;
  }
  return metricasRepositorio.obtenerMetricas(parametros, token);
}
