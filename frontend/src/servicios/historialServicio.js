import * as historialRepositorio from "../repositorios/historialRepositorio.js";

export const INTERVALO_MS = 5000; // cada cuánto se vuelve a pedir el historial para ver los cambios de estado
export const TAMANO_PAGINA = 10;

export function verHistorial({ estado, orden, pagina }, token) {
  const parametros = { ordering: orden, page: pagina, page_size: TAMANO_PAGINA };
  if (estado) parametros.estado = estado;
  return historialRepositorio.listar(parametros, token);
}
