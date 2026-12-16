import { createContext, useCallback, useContext, useEffect, useState } from "react";
import * as loginServicio from "../servicios/loginServicio.js";
import * as cuentaServicio from "../servicios/cuentaServicio.js";

const Contexto = createContext(null);
export const useSesion = () => useContext(Contexto);

export function SesionProvider({ children }) {
  const [sesion, setSesion] = useState(null); // { usuario, accessToken, vence }
  const [cargando, setCargando] = useState(true);

  const renovar = useCallback(async () => {
    try {
      const nueva = await loginServicio.renovarSesion();
      if (nueva) setSesion(nueva);
    } catch (e) {
      if (e.status === 401) { // sin conexion no se cierra la sesion
        loginServicio.olvidarSesion();
        setSesion(null);
      }
    }
  }, []);

  // Al abrir la pagina: si hay token de refresco, se recupera la sesion sin pedir la clave.
  useEffect(() => {
    renovar().finally(() => setCargando(false));
  }, [renovar]);

  // Renueva el token de acceso antes de que venza.
  useEffect(() => {
    if (!sesion) return;
    const espera = Math.max(sesion.vence - Date.now() - loginServicio.ANTICIPO_MS, 0);
    const temporizador = setTimeout(renovar, espera);
    return () => clearTimeout(temporizador);
  }, [sesion, renovar]);

  const ingresar = async (email, password) => setSesion(await loginServicio.ingresarConClave(email, password));
  const canjearCodigo = async (codigo) => setSesion(await loginServicio.ingresarConCodigo(codigo));

  const registrar = async (datos) => setSesion(await cuentaServicio.registrarse(datos));
  const actualizarUsuario = (usuario) => setSesion((actual) => ({ ...actual, usuario }));

  return (
    <Contexto.Provider value={{ sesion, cargando, ingresar, canjearCodigo, registrar, actualizarUsuario }}>
      {children}
     </Contexto.Provider>
  );
}
