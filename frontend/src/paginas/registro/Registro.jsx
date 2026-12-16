import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { validarRegistro } from "../../utilidades/validacionesCuenta.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Campo from "../../componentes/Campo.jsx";
import Pagina from "../../componentes/Pagina.jsx";
import Tarjeta from "../../componentes/Tarjeta.jsx";

const VACIO = { nombre: "", apellido_paterno: "", apellido_materno: "", email: "", telefono: "", nit: "", password: "" };

export default function Registro() {
  const { sesion, cargando, registrar } = useSesion();
  const navegar = useNavigate();
  const [datos, setDatos] = useState(VACIO);
  const [errores, setErrores] = useState({});
  const [errorServidor, setErrorServidor] = useState("");
  const [enviando, setEnviando] = useState(false);

  if (!cargando && sesion) return <Navigate to="/" replace />;

  const cambiar = (e) => setDatos({ ...datos, [e.target.name]: e.target.value });

  async function enviar(e) {
    e.preventDefault();
    setErrorServidor("");
    const encontrados = validarRegistro(datos);
    setErrores(encontrados);
    if (Object.keys(encontrados).length) return; // el error se muestra antes de enviar
    setEnviando(true);
    try {
      await registrar(datos);
      navegar("/", { replace: true });
    } catch (err) {
      setErrorServidor(err.message); // lo escrito se conserva
      setEnviando(false);
    }
  }

  const campo = (id, etiqueta, extra = {}) => (
    <Campo id={id} etiqueta={etiqueta} value={datos[id]} onChange={cambiar} error={errores[id]} {...extra} />
  );

  return (
    <Pagina centrada>
      <Tarjeta titulo="Crear cuenta" texto="Para hacer tus pedidos en El Cortijo.">
        {errorServidor && <Aviso tipo="error">{errorServidor}</Aviso>}

        <form className="formulario" onSubmit={enviar} noValidate>
          {campo("nombre", "Nombre", { autoComplete: "given-name", maxLength: 60 })}
          {campo("apellido_paterno", "Apellido paterno", { autoComplete: "family-name", maxLength: 60 })}
          {campo("apellido_materno", "Apellido materno (opcional)", { maxLength: 60 })}
          {campo("email", "Correo", { type: "email", autoComplete: "username", maxLength: 120 })}
          {campo("telefono", "Teléfono", { type: "tel", autoComplete: "tel", inputMode: "numeric", maxLength: 20 })}
          {campo("nit", "NIT (opcional)", { inputMode: "numeric", maxLength: 20 })}
          {campo("password", "Contraseña (mínimo 8 caracteres)", { type: "password", autoComplete: "new-password" })}
          <Boton type="submit" disabled={enviando}>{enviando ? "Creando cuenta…" : "Crear cuenta"}</Boton>
        </form>

        <p className="separador">¿Ya tienes cuenta?</p>
        <Boton variante="secundario" to="/ingreso">Ingresar</Boton>
      </Tarjeta>
    </Pagina>
  );
}
