import * as cocinaRepositorio from "../repositorios/cocinaRepositorio.js";

export const INTERVALO_MS = 5000; // cada cuánto se vuelve a pedir el tablero: un pedido nuevo aparece solo

export const verTablero = (token) => cocinaRepositorio.tablero(token);

export const verDetalle = (id, token) => cocinaRepositorio.detalle(id, token);
