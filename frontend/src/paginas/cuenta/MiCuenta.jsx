import { useCallback, useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { ROLES } from "../../configuracion/vistasPorRol.js";
import { verCuenta } from "../../servicios/sesionServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";
import Tarjeta from "../../componentes/Tarjeta.jsx";

const nombreDeRol = (id) => ROLES.find((r) => r.id === id)?.titulo ?? id;

export default function MiCuenta() {
  const { usuario, accessToken } = useSesion().sesion;
  const [cuenta, setCuenta] = useState(null);
  const [error, setError] = useState("");

  const cargar = useCallback(async () => {
    setError("");
    try {
      setCuenta(await verCuenta(accessToken));
    } catch (e) {
      setError(e.message);
    }
  }, [accessToken]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  const datos = cuenta && [
    ["Nombre", cuenta.nombre],
    ["Apellido paterno", cuenta.apellido_paterno],
    ["Apellido materno", cuenta.apellido_materno],
    ["Correo", cuenta.email],
    ["Teléfono", cuenta.telefono],
    ["NIT", cuenta.nit],
    ["Roles", cuenta.roles.map(nombreDeRol).join(", ")],
  ];

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina centrada>
        <Tarjeta titulo="Mi cuenta">
          {error && (
            <>
              <Aviso tipo="error">{error}</Aviso>
              <Boton type="button" onClick={cargar}>Reintentar</Boton>
            </>
          )}
          {!error && !cuenta && <p className="pagina__estado">Cargando…</p>}
          {!error && datos && (
            <dl className="cuenta">
              {datos.map(([etiqueta, valor]) => (
                <div className="cuenta__fila" key={etiqueta}>
                  <dt className="cuenta__etiqueta">{etiqueta}</dt>
                  <dd className="cuenta__valor">{valor || "—"}</dd>
                </div>
              ))}
            </dl>
          )}
        </Tarjeta>
      </Pagina>
    </>
  );
}
