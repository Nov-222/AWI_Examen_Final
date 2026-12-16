import { useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { FILTROS_DE_ESTADO, INTERVALO_MS, TAMANO_PAGINA, cambiarPlato, verPlatos } from "../../servicios/platoServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

export default function Platos() {
  const { usuario, accessToken } = useSesion().sesion;
  const [filtro, setFiltro] = useState({ nombre: "", habilitado: "", pagina: 1 });
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState(""); // al consultar
  const [aviso, setAviso] = useState(null); // resultado de habilitar o deshabilitar
  const [cambiando, setCambiando] = useState(null); // id del plato que se está cambiando
  const [intento, setIntento] = useState(0);

  // Se vuelve a pedir cada pocos segundos: si otra persona cambia un plato, se ve sin recargar.
  useEffect(() => {
    let vigente = true; // si el filtro cambia, se ignora la respuesta anterior (CC-2)
    let temporizador;
    const cargar = async () => {
      try {
        const respuesta = await verPlatos(filtro, accessToken);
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

  const cambiar = (cambios) => setFiltro((actual) => ({ ...actual, pagina: 1, ...cambios }));
  const paginas = datos ? Math.max(Math.ceil(datos.count / TAMANO_PAGINA), 1) : 1;

  const alternar = async (plato) => {
    setCambiando(plato.id);
    setAviso(null);
    try {
      const nuevo = await cambiarPlato(plato.id, !plato.habilitado, accessToken); // RN-03
      setAviso({ tipo: "info", texto: `«${nuevo.nombre}» ahora está ${nuevo.habilitado ? "habilitado" : "deshabilitado"}.` });
    } catch (e) {
      setAviso({ tipo: "error", texto: e.message });
    }
    setCambiando(null);
    setIntento((n) => n + 1);
  };

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="cocina__titulo">Platos</h1>
        <p className="cocina__dato">
          Un plato deshabilitado no se puede pedir; los pedidos ya confirmados continúan. {/* RN-04 */}
        </p>

        <div className="platos__filtros">
          <input className="platos__campo" type="search" aria-label="Buscar plato" placeholder="Buscar plato"
            value={filtro.nombre} onChange={(e) => cambiar({ nombre: e.target.value })} />
          <select className="platos__campo" aria-label="Filtrar por estado" value={filtro.habilitado}
            onChange={(e) => cambiar({ habilitado: e.target.value })}>
            {FILTROS_DE_ESTADO.map((f) => <option key={f.valor} value={f.valor}>{f.texto}</option>)}
          </select>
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
              <li className="platos__plato" key={plato.id}>
                <div className="platos__info">
                  <span className="platos__nombre">{plato.nombre}</span>
                  <span className="platos__precio">Bs {plato.precio}</span>
                </div>
                <span className={`platos__estado platos__estado--${plato.habilitado ? "habilitado" : "deshabilitado"}`}>
                  {plato.habilitado ? "Habilitado" : "Deshabilitado"}
                </span>
                <Boton type="button" variante="secundario" disabled={cambiando === plato.id}
                  onClick={() => alternar(plato)}>
                  {plato.habilitado ? "Deshabilitar" : "Habilitar"} {plato.nombre}
                </Boton>
              </li>
            ))}
          </ul>
        )}

        {paginas > 1 && (
          <nav className="platos__paginas" aria-label="Páginas">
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
