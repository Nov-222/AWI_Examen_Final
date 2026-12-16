// Lógica del carrito. No reserva porciones ni guarda totales.
export const CARRITO_VACIO = { platos: {}, modificaciones: "", hora: "" };

export function conCantidad(carrito, platoId, cantidad) {
  const platos = { ...carrito.platos };
  if (cantidad > 0) platos[platoId] = cantidad;
  else delete platos[platoId];
  return { ...carrito, platos };
}

export const contarUnidades = (carrito) => Object.values(carrito.platos).reduce((suma, n) => suma + n, 0);

// Motivo por el que no se puede sumar otra unidad del plato; "" si se puede.
export function limiteAlSumar(carrito, plato, maximo) {
  if (maximo && contarUnidades(carrito) >= maximo) return `Llegaste al máximo de ${maximo} platos por pedido.`; // RN-02
  const cantidad = carrito.platos[plato.id] ?? 0;
  if (plato.se_puede_agregar && cantidad >= plato.porciones_disponibles) return "No quedan más porciones de este plato.";
  return "";
}

export const lineas = (carrito, platos) =>
  platos.filter((p) => carrito.platos[p.id] > 0).map((p) => ({ plato: p, cantidad: carrito.platos[p.id] }));

// Se suma en centavos para no arrastrar errores de decimales.
export const calcularTotal = (filas) =>
  (filas.reduce((suma, f) => suma + Math.round(Number(f.plato.precio) * 100) * f.cantidad, 0) / 100).toFixed(2);

// Hora que se propone: la mínima del servidor más un margen, en múltiplos de 5 minutos.
export function horaPropuesta(minima) {
  if (!minima) return "";
  const [h, m] = minima.split(":").map(Number);
  const total = Math.min(Math.ceil((h * 60 + m + 5) / 5) * 5, 23 * 60 + 59);
  return [Math.floor(total / 60), total % 60].map((n) => String(n).padStart(2, "0")).join(":");
}
