import { useEffect, useRef, useState } from "react";
import { INTERVALO_MS, verDetalle } from "../../servicios/cocinaServicio.js";
import { AVANCES } from "../../configuracion/avancesCocina.js";
import { cambiarEstado } from "../../servicios/estadoServicio.js";
import { etiquetaDeEstado, fechaCorta } from "../../utilidades/formatoPedido.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";

// Panel con el detalle de un pedido. Se vuelve a pedir cada pocos segundos para que el estado no quede viejo.
export default function DetallePedido({ id, token, alCerrar, alCambiar }) {
  const [pedido, setPedido] = useState(null);
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [aviso, setAviso] = useState(null); // { tipo, texto } del último cambio de estado
  const cambios = useRef(0); // para ignorar una consulta que salió antes de un cambio

  useEffect(() => {
    let vigente = true;
    let temporizador;
    setPedido(null);
    setAviso(null);
    const cargar = async () => {
      try {
        const antes = cambios.current;
        const datos = await verDetalle(id, token);
        if (!vigente) return;
        if (antes === cambios.current) setPedido(datos);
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
  }, [id, token]);

  useEffect(() => {
    const alTeclear = (e) => e.key === "Escape" && alCerrar();
    window.addEventListener("keydown", alTeclear);
    return () => window.removeEventListener("keydown", alTeclear);
  }, [alCerrar]);

  const avanzar = async (nuevo) => {
    setEnviando(true);
    setAviso(null);
    try {
      const respuesta = await cambiarEstado(id, nuevo, token);
      cambios.current += 1;
      setPedido((actual) => ({ ...actual, estado: respuesta.estado }));
      if (respuesta.advertencia) setAviso({ tipo: "info", texto: respuesta.advertencia }); // RN-16
      alCambiar();
    } catch (e) {
      setAviso({ tipo: "error", texto: e.message }); // RN-01, RN-10
    }
    setEnviando(false);
  };

  return (
    <section className="cocina__detalle" role="dialog" aria-label={`Detalle del pedido ${id}`}>
      <div className="cocina__detalle-cabecera">
        <h2 className="cocina__detalle-titulo">Pedido n.º {id}</h2>
        <Boton type="button" variante="secundario" onClick={alCerrar}>Cerrar</Boton>
      </div>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!pedido && !error && <p className="pagina__estado">Cargando…</p>}

      {pedido && (
        <>
          <p className={`cocina__estado cocina__estado--${pedido.estado}`}>{etiquetaDeEstado(pedido.estado)}</p>
          <p className="cocina__dato"><strong>Cliente:</strong> {pedido.cliente.nombre}</p>
          <p className="cocina__dato"><strong>Teléfono:</strong> {pedido.cliente.telefono || "Sin teléfono"}</p>
          <p className="cocina__dato">
            <strong>Recojo:</strong> {fechaCorta(pedido.fecha_recojo)} a las {pedido.hora_recojo}
          </p>

          <ul className="cocina__platos">
            {pedido.platos.map((linea) => (
              <li className="cocina__plato" key={linea.plato_id}>
                <span>{linea.cantidad} × {linea.nombre}</span>
                <span>Bs {linea.subtotal}</span>
              </li>
            ))}
          </ul>

          {pedido.modificaciones
            ? <p className="cocina__modificaciones"><strong>Modificaciones:</strong> {pedido.modificaciones}</p>
            : <p className="cocina__dato">Sin modificaciones.</p>}
          <p className="cocina__total">Total: Bs {pedido.total}</p>

          {aviso?.tipo === "error" && <Aviso tipo="error">{aviso.texto}</Aviso>}
          {aviso?.tipo === "info" && ( // RN-16
            <div className="cocina__toast" role="status">
              <span>⚠ {aviso.texto}</span>
              <button type="button" className="cocina__toast-cerrar" aria-label="Cerrar advertencia"
                onClick={() => setAviso(null)}>×</button>
            </div>
          )}
          {AVANCES[pedido.estado] && (
            <Boton type="button" disabled={enviando} onClick={() => avanzar(AVANCES[pedido.estado].estado)}>
              {enviando ? "Guardando…" : AVANCES[pedido.estado].texto}
            </Boton>
          )}
        </>
      )}
    </section>
  );
}
