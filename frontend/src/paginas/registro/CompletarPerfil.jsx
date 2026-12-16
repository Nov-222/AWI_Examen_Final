import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import * as cuentaServicio from "../../servicios/cuentaServicio.js";
import { validarPerfil } from "../../utilidades/validacionesCuenta.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Campo from "../../componentes/Campo.jsx";
import Pagina from "../../componentes/Pagina.jsx";
import Tarjeta from "../../componentes/Tarjeta.jsx";

// Paso obligatorio tras entrar por primera vez con Google o GitHub.
export default function CompletarPerfil() {
  const { sesion, actualizarUsuario } = useSesion();
  const navegar = useNavigate();
  const [datos, setDatos] = useState({ telefono: "", apellido_paterno: "" });
  const [errores, setErrores] = useState({});
  const [errorServidor, setErrorServidor] = useState("");
  const [enviando, setEnviando] = useState(false);

  const { usuario, accessToken } = sesion;
  if (usuario.perfil_completo) return <Navigate to="/" replace />;
  const pedirApellido = !usuario.apellido_paterno; // algunos proveedores no lo entregan

  const cambiar = (e) => setDatos({ ...datos, [e.target.name]: e.target.value });

  async function enviar(e) {
    e.preventDefault();
    setErrorServidor("");
    const encontrados = validarPerfil(datos, pedirApellido);
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return;
    setEnviando(true);
    try {
      actualizarUsuario(await cuentaServicio.completarPerfil(datos, accessToken));
      navegar("/", { replace: true });
    } catch (err) {
      setErrorServidor(err.message);
      setEnviando(false);
    }
  }

  return (
    <Pagina centrada>
      <Tarjeta titulo="Completa tu perfil" texto={`Hola, ${usuario.nombre}. Necesitamos tu teléfono para identificarte cuando recojas tu pedido.`}>
        {errorServidor && <Aviso tipo="error">{errorServidor}</Aviso>}

        <form className="formulario" onSubmit={enviar} noValidate>
          {pedirApellido && (
            <Campo id="apellido_paterno" etiqueta="Apellido paterno" autoComplete="family-name" maxLength={60}
                   value={datos.apellido_paterno} onChange={cambiar} error={errores.apellido_paterno} />
          )}
          <Campo id="telefono" etiqueta="Teléfono" type="tel" autoComplete="tel" inputMode="numeric" maxLength={20}
                 value={datos.telefono} onChange={cambiar} error={errores.telefono} />
          <Boton type="submit" disabled={enviando}>{enviando ? "Guardando…" : "Guardar y continuar"}</Boton>
        </form>
      </Tarjeta>
    </Pagina>
  );
}
