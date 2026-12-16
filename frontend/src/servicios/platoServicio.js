import * as platoRepositorio from "../repositorios/platoRepositorio.js";

export const INTERVALO_MS = 5000;
export const TAMANO_PAGINA = 20;

export const FILTROS_DE_ESTADO = [
  { valor: "", texto: "Todos" },
  { valor: "true", texto: "Habilitados" },
  { valor: "false", texto: "Deshabilitados" },
];

export const verPlatos = ({ nombre, habilitado, pagina }, token) =>
  platoRepositorio.listar({ nombre, habilitado, page: pagina, page_size: TAMANO_PAGINA }, token);

export const cambiarPlato = (id, habilitado, token) => platoRepositorio.cambiar(id, habilitado, token);
