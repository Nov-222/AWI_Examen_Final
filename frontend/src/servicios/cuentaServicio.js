import * as cuentaRepositorio from "../repositorios/cuentaRepositorio.js";
import { aSesion } from "./loginServicio.js";

// Los campos opcionales vacios no se envian.
const sinVacios = (datos) =>
  Object.fromEntries(Object.entries(datos).filter(([, v]) => typeof v !== "string" || v.trim() !== ""));

// Crea la cuenta y devuelve la sesion iniciada. El rol lo asigna el servidor.
export const registrarse = async (datos) => aSesion(await cuentaRepositorio.registrar(sinVacios(datos)));

// Devuelve el usuario actualizado (con perfil_completo).
export const completarPerfil = async (datos, token) =>
  (await cuentaRepositorio.completarPerfil(sinVacios(datos), token)).usuario;
