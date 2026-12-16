import { useState } from "react";
import { Link } from "react-router-dom";
import { cerrarSesion } from "../servicios/sesionServicio.js";

export default function Encabezado({ usuario }) {
  const [saliendo, setSaliendo] = useState(false);
  const salir = () => {
    setSaliendo(true);
    cerrarSesion();
  };

  return (
    <header className="encabezado">
      <Link className="encabezado__marca" to="/">El Cortijo</Link>
      <nav className="encabezado__acciones">
        <Link className="encabezado__usuario" to="/cuenta" title="Mi cuenta">{usuario}</Link>
        <button type="button" className="encabezado__salir" onClick={salir} disabled={saliendo}>
          {saliendo ? "Cerrando…" : "Cerrar sesión"}
        </button>
      </nav>
    </header>
  );
}
