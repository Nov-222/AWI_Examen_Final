import { useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { MODOS_FECHA } from "../../configuracion/opcionesFinanzas.js";
import { verMetricas } from "../../servicios/metricasServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";

const FILTRO_INICIAL = { modo: "todas", fecha: "", desde: "", hasta: "" };

function Destacado({ etiqueta, plato }) {
  return (
    <div className="metricas__tarjeta">
      <p className="metricas__etiqueta">{etiqueta}</p>
      <p className="metricas__valor">{plato ? plato.nombre : "Sin ventas"}</p>
      {plato && <p className="metricas__detalle">{plato.cantidad} vendidos</p>}
    </div>
  );
}

export default function Metricas() {
  const { usuario, accessToken } = useSesion().sesion;
  const [filtro, setFiltro] = useState(FILTRO_INICIAL);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");
  const [intento, setIntento] = useState(0);

  // Cada cambio de filtro vuelve a pedir las métricas: el cálculo y el filtrado los hace el servidor.
  useEffect(() => {
    let vigente = true; // si el filtro cambia, se ignora la respuesta anterior
    verMetricas(filtro, accessToken)
      .then((respuesta) => {
        if (!vigente) return;
        setDatos(respuesta);
        setError("");
      })
      .catch((e) => vigente && setError(e.message));
    return () => {
      vigente = false;
    };
  }, [filtro, accessToken, intento]);

  const cambiar = (cambios) => setFiltro((actual) => ({ ...actual, ...cambios }));

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <main className="finanzas">
        <h1 className="finanzas__titulo">Métricas</h1>
        <Boton to="/" variante="secundario">Volver al inicio</Boton>

        <div className="finanzas__filtros">
          <label className="finanzas__filtro">
            <span>Fechas</span>
            <select className="finanzas__campo" value={filtro.modo} onChange={(e) => cambiar({ modo: e.target.value })}>
              {MODOS_FECHA.map((m) => <option key={m.id} value={m.id}>{m.etiqueta}</option>)}
            </select>
          </label>
          {filtro.modo === "dia" && (
            <label className="finanzas__filtro">
              <span>Fecha</span>
              <input className="finanzas__campo" type="date" value={filtro.fecha}
                onChange={(e) => cambiar({ fecha: e.target.value })} />
            </label>
          )}
          {filtro.modo === "rango" && (
            <>
              <label className="finanzas__filtro">
                <span>Desde</span>
                <input className="finanzas__campo" type="date" value={filtro.desde}
                  onChange={(e) => cambiar({ desde: e.target.value })} />
              </label>
              <label className="finanzas__filtro">
                <span>Hasta</span>
                <input className="finanzas__campo" type="date" value={filtro.hasta}
                  onChange={(e) => cambiar({ hasta: e.target.value })} />
              </label>
            </>
          )}
        </div>

        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!datos && !error && <p className="finanzas__nota">Cargando…</p>}

        {datos && (
          <>
            <div className="metricas__tarjetas">
              <div className="metricas__tarjeta">
                <p className="metricas__etiqueta">Ingresos</p>
                <p className="metricas__valor">Bs {datos.ingresos}</p>
                <p className="metricas__detalle">Sin reembolsos</p>
              </div>
              <div className="metricas__tarjeta">
                <p className="metricas__etiqueta">Platos vendidos</p>
                <p className="metricas__valor">{datos.total_platos_vendidos}</p>
              </div>
              <Destacado etiqueta="Más vendido" plato={datos.plato_mas_vendido} />
              <Destacado etiqueta="Menos vendido" plato={datos.plato_menos_vendido} />
            </div>

            <div className="finanzas__caja">
              <table className="finanzas__tabla">
                <thead>
                  <tr>
                    <th scope="col">Plato</th>
                    <th scope="col" className="finanzas__derecha">Vendidos</th>
                  </tr>
                </thead>
                <tbody>
                  {datos.platos.map((plato) => (
                    <tr key={plato.id}>
                      <td>{plato.nombre}</td>
                      <td className="finanzas__derecha">{plato.cantidad}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </main>
    </>
  );
}
