// Botón que se ofrece según el estado actual (HU-09). El servidor decide si el cambio es válido.
export const AVANCES = {
  pendiente: { estado: "en_preparacion", texto: "Empezar a preparar" },
  en_preparacion: { estado: "preparado", texto: "Marcar como preparado" },
  preparado: { estado: "recogido", texto: "Marcar como recogido" },
};
