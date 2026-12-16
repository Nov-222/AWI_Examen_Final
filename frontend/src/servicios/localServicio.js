import * as localRepositorio from "../repositorios/localRepositorio.js";

export const INTERVALO_MS = 5000;

export const verLocal = (token) => localRepositorio.ver(token);
export const abrirLocal = (habilitar, token) => localRepositorio.abrir(habilitar, token);
export const cerrarLocal = (token) => localRepositorio.cerrar(token);
