import { ESTADOS } from "../configuracion/estadosPedido.js";

export const etiquetaDeEstado = (estado) => ESTADOS.find((e) => e.id === estado)?.etiqueta ?? estado;

// La API ya entrega las fechas en hora de La Paz ("2026-12-16T12:00:00-04:00" o "2026-12-16"): solo se recortan.
export function fechaCorta(iso) {
  const [anio, mes, dia] = iso.slice(0, 10).split("-");
  return `${dia}/${mes}/${anio}`;
}

export const horaDe = (iso) => iso.slice(11, 16);
