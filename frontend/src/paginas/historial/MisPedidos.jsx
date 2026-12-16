import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { ESTADOS } from "../../configuracion/estadosPedido.js";
import { INTERVALO_MS, TAMANO_PAGINA, verHistorial } from "../../servicios/historialServicio.js";
import { etiquetaDeEstado, fechaCorta, horaDe } from "../../utilidades/formatoPedido.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

export default function MisPedidos() {
  const { usuario, accessToken } = useSesion().sesion;
  const pedidoNuevo = useLocation().state?.pedidoNuevo; // llega desde el carrito al terminar la compra (HU-06)
  const [filtro, setFiltro] = useState({ estado: "", orden: "-creado_en", pagina: 1 });
  const [historial, setHistorial] = useState(null);
  const [error, setError] = useState("");
  const [intento, setIntento] = useState(0);

  // El historial se pide de nuevo cada pocos segundos: el estado cambia sin recargar la página.
  useEffect(() => {
    let vigente = true; // si el filtro cambia, se ignora la respuesta anterior
    let temporizador;
    const cargar = async () => {
      try {
        const datos = await verHistorial(filtro, accessToken);
        if (!vigente) return;
        setHistorial(datos);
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
  }, [filtro, accessToken, intento]);

  const cambiar = (cambios) => setFiltro((actual) => ({ ...actual, pagina: 1, ...cambios }));
  const paginas = historial ? Math.max(Math.ceil(historial.count / TAMANO_PAGINA), 1) : 1;

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="historial__titulo">Mis pedidos</h1>
        <Boton to="/menu" variante="secundario">Volver al menú</Boton>

        {pedidoNuevo && <Aviso>Tu pedido n.º {pedidoNuevo} quedó confirmado y pagado con QR (simulado).</Aviso>}

        <div className="historial__filtros">
          <select className="historial__campo" aria-label="Filtrar por estado" value={filtro.estado}
            onChange={(e) => cambiar({ estado: e.target.value })}>
            <option value="">Todos los estados</option>
            {ESTADOS.map((e) => <option key={e.id} value={e.id}>{e.etiqueta}</option>)}
          </select>
          <select className="historial__campo" aria-label="Ordenar" value={filtro.orden}
            onChange={(e) => cambiar({ orden: e.target.value })}>
            <option value="-creado_en">Más recientes primero</option>
            <option value="creado_en">Más antiguos primero</option>
          </select>
        </div>
        <p className="pagina__estado">El estado de tus pedidos se actualiza solo.</p>

        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!historial && !error && <p className="pagina__estado">Cargando…</p>}
        {historial && historial.results.length === 0 && (
          <p className="pagina__estado">
            {filtro.estado ? "No tienes pedidos con ese estado." : "Todavía no tienes pedidos."}
          </p>
        )}

        {historial && (
          <ul className="historial__lista">
            {historial.results.map((pedido) => (
              <li className="historial__pedido" key={pedido.id}>
                <div className="historial__cabecera">
                  <h2 className="historial__numero">Pedido n.º {pedido.id}</h2>
                  <span className={`historial__estado historial__estado--${pedido.estado}`}>
                    {etiquetaDeEstado(pedido.estado)}
                  </span>
                </div>
                <p className="historial__dato">
                  Hecho el {fechaCorta(pedido.creado_en)} a las {horaDe(pedido.creado_en)}
                </p>

                <ul className="historial__platos">
                  {pedido.platos.map((linea) => (
                    <li className="historial__plato" key={linea.plato_id}>
                      <span>{linea.cantidad} × {linea.nombre}</span>
                      <span>Bs {linea.subtotal}</span>
                    </li>
                  ))}
                </ul>

                {pedido.modificaciones && <p className="historial__dato">Modificaciones: {pedido.modificaciones}</p>}
                <p className="historial__dato">
                  Recojo: {fechaCorta(pedido.fecha_recojo)} a las {pedido.hora_recojo}
                </p>
                <p className="historial__total">Total: Bs {pedido.total}</p>
              </li>
            ))}
          </ul>
        )}

        {paginas > 1 && (
          <nav className="historial__paginas" aria-label="Páginas">
            <Boton type="button" variante="secundario" disabled={filtro.pagina <= 1}
              onClick={() => cambiar({ pagina: filtro.pagina - 1 })}>Anterior</Boton>
            <span>{filtro.pagina} / {paginas}</span>
            <Boton type="button" variante="secundario" disabled={filtro.pagina >= paginas}
              onClick={() => cambiar({ pagina: filtro.pagina + 1 })}>Siguiente</Boton>
          </nav>
        )}
      </Pagina>
    </>
  );
}
