// Opciones del historial general (HU-13). `id` es el valor que entiende la API.
export const MODOS_FECHA = [
  { id: "todas", etiqueta: "Todas las fechas" },
  { id: "dia", etiqueta: "Un día" },
  { id: "rango", etiqueta: "Rango de fechas" },
];

export const ORDENES = [
  { id: "-creado_en", etiqueta: "Más recientes primero" },
  { id: "creado_en", etiqueta: "Más antiguos primero" },
  { id: "-total", etiqueta: "Mayor total primero" },
  { id: "total", etiqueta: "Menor total primero" },
  { id: "cliente", etiqueta: "Cliente (A-Z)" },
  { id: "-cliente", etiqueta: "Cliente (Z-A)" },
  { id: "estado", etiqueta: "Estado (A-Z)" },
];
