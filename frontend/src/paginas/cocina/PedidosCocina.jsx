import { useCallback, useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { COLUMNAS } from "../../configuracion/columnasCocina.js";
import { INTERVALO_MS, verTablero } from "../../servicios/cocinaServicio.js";
import { etiquetaDeEstado, fechaCorta } from "../../utilidades/formatoPedido.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import EstadoLocal from "../../componentes/EstadoLocal.jsx";
import DetallePedido from "./DetallePedido.jsx";

export default function PedidosCocina() {
  const { usuario, accessToken } = useSesion().sesion;
  const [tablero, setTablero] = useState(null);
  const [error, setError] = useState("");
  const [intento, setIntento] = useState(0);
  const [abierto, setAbierto] = useState(null);
  const cerrar = useCallback(() => setAbierto(null), []);

  // El tablero se pide de nuevo cada pocos segundos: un pedido nuevo aparece sin recargar la página.
  useEffect(() => {
    let vigente = true;
    let temporizador;
    const cargar = async () => {
      try {
        const datos = await verTablero(accessToken);
        if (!vigente) return;
        setTablero({ ...datos, columnas: Object.fromEntries(datos.columnas.map((c) => [c.id, c])) });
        setError("");
      } catch (e) {
        if (vigente) setError(e.message);
      }
      if (vigente) temporizador = setTimeout(cargar, INTERVALO_MS);
    };
    cargar();
    return () => {
      vigente = false;
      clearTimeout(temporizador);
    };
  }, [accessToken, intento]);

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <main className="cocina">
        <h1 className="cocina__titulo">Pedidos</h1>
        <EstadoLocal abierto={tablero?.local_abierto} />
        <p className="cocina__nota">
          {tablero ? `Jornada del ${fechaCorta(tablero.fecha)}. ` : ""}El tablero se actualiza solo.
        </p>

        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!tablero && !error && <p className="cocina__nota">Cargando…</p>}

        {tablero && (
          <div className="cocina__tablero">
            {COLUMNAS.map(({ id, titulo }) => {
              const columna = tablero.columnas[id] ?? { count: 0, results: [] };
              return (
                <section className="cocina__columna" key={id} aria-label={titulo}>
                  <h2 className="cocina__columna-titulo">{titulo} <span>({columna.count})</span></h2>
                  {columna.count > columna.results.length && (
                    <p className="cocina__nota">Mostrando {columna.results.length} de {columna.count}.</p>
                  )}
                  {columna.results.length === 0 && <p className="cocina__vacio">Sin pedidos.</p>}

                  <ul className="cocina__lista">
                    {columna.results.map((pedido) => (
                      <li key={pedido.id}>
                        <button type="button"
                          className={`cocina__tarjeta ${pedido.con_modificaciones ? "cocina__tarjeta--modificada" : ""}`}
                          onClick={() => setAbierto(pedido.id)}>
                          <span className="cocina__numero">Pedido n.º {pedido.id}</span>
                          <span className="cocina__cliente">{pedido.cliente}</span>
                          <span className="cocina__dato">
                            Recojo: {fechaCorta(pedido.fecha_recojo)} {pedido.hora_recojo}
                          </span>
                          <span className="cocina__dato">{pedido.unidades} platos · Bs {pedido.total}</span>
                          {id === "finalizados" && (
                            <span className="cocina__dato">{etiquetaDeEstado(pedido.estado)}</span>
                          )}
                          {pedido.con_modificaciones && (
                            <span className="cocina__etiqueta">Con modificaciones</span>
                          )}
                        </button>
                      </li>
                    ))}
                  </ul>
                </section>
              );
            })}
          </div>
        )}

        {abierto && <DetallePedido id={abierto} token={accessToken} alCerrar={cerrar} alCambiar={() => setIntento((n) => n + 1)} />}
      </main>
    </>
  );
}
