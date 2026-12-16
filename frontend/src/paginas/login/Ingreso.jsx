import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { urlProveedor } from "../../servicios/loginServicio.js";
import { validarIngreso } from "../../utilidades/validaciones.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Campo from "../../componentes/Campo.jsx";
import Pagina from "../../componentes/Pagina.jsx";
import Tarjeta from "../../componentes/Tarjeta.jsx";

export default function Ingreso() {
  const { sesion, cargando, ingresar } = useSesion();
  const navegar = useNavigate();
  const [datos, setDatos] = useState({ email: "", password: "" });
  const [errores, setErrores] = useState({});
  const [errorServidor, setErrorServidor] = useState("");
  const [enviando, setEnviando] = useState(false);

  if (!cargando && sesion) return <Navigate to="/" replace />;

  const cambiar = (e) => setDatos({ ...datos, [e.target.name]: e.target.value });

  async function enviar(e) {
    e.preventDefault();
    setErrorServidor("");
    const encontrados = validarIngreso(datos);
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return; // el error se muestra antes de enviar
    setEnviando(true);
    try {
      await ingresar(datos.email.trim(), datos.password);
      navegar("/", { replace: true });
    } catch (err) {
      setErrorServidor(err.message); // lo escrito se conserva
      setEnviando(false);
    }
  }

  return (
    <Pagina centrada>
      <Tarjeta titulo="El Cortijo" texto="Ingresa para hacer o atender pedidos.">
        {errorServidor && <Aviso tipo="error">{errorServidor}</Aviso>}

        <form className="formulario" onSubmit={enviar} noValidate>
          <Campo id="email" etiqueta="Correo" type="email" autoComplete="username"
                 value={datos.email} onChange={cambiar} error={errores.email} />
          <Campo id="password" etiqueta="Contraseña" type="password" autoComplete="current-password"
                 value={datos.password} onChange={cambiar} error={errores.password} />
          <Boton type="submit" disabled={enviando}>{enviando ? "Ingresando…" : "Ingresar"}</Boton>
        </form>

        <p className="separador">o</p>

        <Boton variante="secundario" href={urlProveedor("google")}>Continuar con Google</Boton>
        <Boton variante="secundario" href={urlProveedor("github")}>Continuar con GitHub</Boton>

        <p className="separador">¿No tienes cuenta?</p>
        <Boton variante="secundario" to="/registro">Crear cuenta</Boton>
      </Tarjeta>
    </Pagina>
  );
}
