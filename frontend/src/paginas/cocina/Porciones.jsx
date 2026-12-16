import { useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { INTERVALO_MS, TAMANO_PAGINA, registrarPorciones, verPorciones } from "../../servicios/porcionServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

export default function Porciones() {
  const { usuario, accessToken } = useSesion().sesion;
  const [filtro, setFiltro] = useState({ nombre: "", pagina: 1 });
  const [datos, setDatos] = useState(null);
  const [borradores, setBorradores] = useState({}); // lo escrito y aún no guardado, por plato
  const [error, setError] = useState(""); // al consultar
  const [aviso, setAviso] = useState(null); // resultado de guardar
  const [guardando, setGuardando] = useState(null);
  const [intento, setIntento] = useState(0);

  useEffect(() => {
    let vigente = true;
    let temporizador;
    const cargar = async () => {
      try {
        const respuesta = await verPorciones(filtro, accessToken);
        if (!vigente) return;
        setDatos(respuesta);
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

  const paginas = datos ? Math.max(Math.ceil(datos.count / TAMANO_PAGINA), 1) : 1;
  const irA = (pagina) => setFiltro((actual) => ({ ...actual, pagina }));

  const guardar = async (evento, plato) => {
    evento.preventDefault();
    const texto = String(borradores[plato.plato_id] ?? plato.porciones_totales ?? "").trim();
    if (!/^\d+$/.test(texto)) {
      setAviso({ tipo: "error", texto: `Escribe un número entero de porciones para «${plato.nombre}».` });
      return;
    }
    setGuardando(plato.plato_id);
    setAviso(null);
    try {
      await registrarPorciones(plato.plato_id, Number(texto), accessToken);
      setBorradores(({ [plato.plato_id]: _, ...resto }) => resto);
      setAviso({ tipo: "info", texto: `Porciones de «${plato.nombre}» guardadas.` });
    } catch (e) {
      setAviso({ tipo: "error", texto: e.message }); // RN-15
    }
    setGuardando(null);
    setIntento((n) => n + 1);
  };

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="cocina__titulo">Porciones del día</h1>
        {datos && <p className="cocina__dato">Fecha: {datos.fecha}</p>}
        {datos?.local_abierto && <Aviso>El local está abierto: ciérralo para cambiar las porciones.</Aviso>} {/* RN-15 */}

        <div className="platos__filtros">
          <input className="platos__campo" type="search" aria-label="Buscar plato" placeholder="Buscar plato"
            value={filtro.nombre} onChange={(e) => setFiltro({ nombre: e.target.value, pagina: 1 })} />
        </div>

        {aviso && <Aviso tipo={aviso.tipo}>{aviso.texto}</Aviso>}
        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!datos && !error && <p className="pagina__estado">Cargando…</p>}
        {datos && datos.results.length === 0 && <p className="pagina__estado">No hay platos para mostrar.</p>}

        {datos && (
          <ul className="platos__lista">
            {datos.results.map((plato) => (
              <li key={plato.plato_id}>
                <form className="platos__plato" noValidate onSubmit={(e) => guardar(e, plato)}>
                  <div className="platos__info">
                    <span className="platos__nombre">{plato.nombre}</span>
                    <span className="platos__precio">
                      {plato.porciones_totales === null
                        ? "Sin registrar hoy"
                        : `Reservadas: ${plato.porciones_reservadas}. Disponibles: ${plato.porciones_disponibles}`}
                    </span>
                  </div>
                  <input className="platos__campo" type="number" min="0" step="1" inputMode="numeric"
                    aria-label={`Porciones totales de ${plato.nombre}`} disabled={datos.local_abierto}
                    value={borradores[plato.plato_id] ?? plato.porciones_totales ?? ""}
                    onChange={(e) => setBorradores((b) => ({ ...b, [plato.plato_id]: e.target.value }))} />
                  <Boton type="submit" disabled={datos.local_abierto || guardando === plato.plato_id}>Guardar</Boton>
                </form>
              </li>
            ))}
          </ul>
        )}

        {paginas > 1 && (
          <nav className="platos__paginas" aria-label="Páginas">
            <Boton type="button" variante="secundario" disabled={filtro.pagina <= 1}
              onClick={() => irA(filtro.pagina - 1)}>Anterior</Boton>
            <span>{filtro.pagina} / {paginas}</span>
            <Boton type="button" variante="secundario" disabled={filtro.pagina >= paginas}
              onClick={() => irA(filtro.pagina + 1)}>Siguiente</Boton>
          </nav>
        )}
      </Pagina>
    </>
  );
}
