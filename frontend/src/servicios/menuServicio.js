import * as menuRepositorio from "../repositorios/menuRepositorio.js";

export const INTERVALO_MS = 5000; // cada cuánto se vuelve a pedir el menú (CC-5)
export const TAMANO_PAGINA = 10;

export const verMenu = ({ nombre, orden, pagina }, token) =>
  menuRepositorio.listar({ nombre, ordering: orden, page: pagina, page_size: TAMANO_PAGINA }, token);
