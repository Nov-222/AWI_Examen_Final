import { useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { ESTADOS } from "../../configuracion/estadosPedido.js";
import { MODOS_FECHA, ORDENES } from "../../configuracion/opcionesFinanzas.js";
import { TAMANO_PAGINA, verHistorialGeneral } from "../../servicios/finanzasServicio.js";
import { etiquetaDeEstado, fechaCorta, horaDe } from "../../utilidades/formatoPedido.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";

const FILTRO_INICIAL = { modo: "todas", fecha: "", desde: "", hasta: "", estado: "", orden: "-creado_en", pagina: 1 };

export default function HistorialGeneral() {
  const { usuario, accessToken } = useSesion().sesion;
  const [filtro, setFiltro] = useState(FILTRO_INICIAL);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");
  const [intento, setIntento] = useState(0);

  // Cada cambio de filtro, orden o página vuelve a pedir la lista: el filtrado y el orden los hace el servidor.
  useEffect(() => {
    let vigente = true; // si el filtro cambia, se ignora la respuesta anterior
    verHistorialGeneral(filtro, accessToken)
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

  const cambiar = (cambios) => setFiltro((actual) => ({ ...actual, pagina: 1, ...cambios }));
  const paginas = datos ? Math.max(Math.ceil(datos.count / TAMANO_PAGINA), 1) : 1;

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <main className="finanzas">
        <h1 className="finanzas__titulo">Historial general</h1>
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
          <label className="finanzas__filtro">
            <span>Estado</span>
            <select className="finanzas__campo" value={filtro.estado} onChange={(e) => cambiar({ estado: e.target.value })}>
              <option value="">Todos los estados</option>
              {ESTADOS.map((e) => <option key={e.id} value={e.id}>{e.etiqueta}</option>)}
            </select>
          </label>
          <label className="finanzas__filtro">
            <span>Ordenar por</span>
            <select className="finanzas__campo" value={filtro.orden} onChange={(e) => cambiar({ orden: e.target.value })}>
              {ORDENES.map((o) => <option key={o.id} value={o.id}>{o.etiqueta}</option>)}
            </select>
          </label>
        </div>

        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!datos && !error && <p className="finanzas__nota">Cargando…</p>}
        {datos && <p className="finanzas__nota">{datos.count} pedidos</p>}
        {datos && datos.results.length === 0 && <p className="finanzas__nota">No hay pedidos con esos filtros.</p>}

        {datos && datos.results.length > 0 && (
          <div className="finanzas__caja">
            <table className="finanzas__tabla">
              <thead>
                <tr>
                  <th scope="col">Pedido</th>
                  <th scope="col">Fecha</th>
                  <th scope="col">Cliente</th>
                  <th scope="col" className="finanzas__derecha">Total</th>
                  <th scope="col">Estado</th>
                </tr>
              </thead>
              <tbody>
                {datos.results.map((pedido) => (
                  <tr key={pedido.id}>
                    <td>n.º {pedido.id}</td>
                    <td>{fechaCorta(pedido.creado_en)} {horaDe(pedido.creado_en)}</td>
                    <td>{pedido.cliente}</td>
                    <td className="finanzas__derecha">Bs {pedido.total}</td>
                    <td>
                      <span className={`finanzas__estado finanzas__estado--${pedido.estado}`}>
                        {etiquetaDeEstado(pedido.estado)}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {paginas > 1 && (
          <nav className="finanzas__paginas" aria-label="Páginas">
            <Boton type="button" variante="secundario" disabled={filtro.pagina <= 1}
              onClick={() => cambiar({ pagina: filtro.pagina - 1 })}>Anterior</Boton>
            <span>{filtro.pagina} / {paginas}</span>
            <Boton type="button" variante="secundario" disabled={filtro.pagina >= paginas}
              onClick={() => cambiar({ pagina: filtro.pagina + 1 })}>Siguiente</Boton>
          </nav>
        )}
      </main>
    </>
  );
}
