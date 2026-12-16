import * as estadoRepositorio from "../repositorios/estadoRepositorio.js";

export const cambiarEstado = (id, estado, token) => estadoRepositorio.cambiar(id, estado, token);
