import * as porcionRepositorio from "../repositorios/porcionRepositorio.js";

export const INTERVALO_MS = 5000;
export const TAMANO_PAGINA = 20;

export const verPorciones = ({ nombre, pagina }, token) =>
  porcionRepositorio.listar({ nombre, page: pagina, page_size: TAMANO_PAGINA }, token);

export const registrarPorciones = (platoId, totales, token) => porcionRepositorio.registrar(platoId, totales, token);
