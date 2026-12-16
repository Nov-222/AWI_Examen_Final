import { useEffect, useState } from "react";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { INTERVALO_MS, abrirLocal, cerrarLocal, verLocal } from "../../servicios/localServicio.js";
import Aviso from "../../componentes/Aviso.jsx";
import Boton from "../../componentes/Boton.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import EstadoLocal from "../../componentes/EstadoLocal.jsx";
import Pagina from "../../componentes/Pagina.jsx";

export default function Local() {
  const { usuario, accessToken } = useSesion().sesion;
  const [local, setLocal] = useState(null);
  const [error, setError] = useState(""); // al consultar
  const [aviso, setAviso] = useState(null); // resultado de abrir o cerrar
  const [marcados, setMarcados] = useState([]); // platos que se habilitarán al abrir
  const [enviando, setEnviando] = useState(false);
  const [intento, setIntento] = useState(0);

  useEffect(() => {
    let vigente = true;
    let temporizador;
    const cargar = async () => {
      try {
        const datos = await verLocal(accessToken);
        if (!vigente) return;
        setLocal(datos);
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

  const enviar = async (accion) => {
    setEnviando(true);
    setAviso(null);
    try {
      setAviso({ tipo: "info", texto: await accion() });
      setMarcados([]);
    } catch (e) {
      setAviso({ tipo: "error", texto: e.message }); // RN-07
    }
    setEnviando(false);
    setIntento((n) => n + 1);
  };

  const abrir = () =>
    enviar(async () => {
      await abrirLocal(marcados, accessToken);
      return "Local abierto: ya se aceptan pedidos."; // RN-13
    });

  const cerrar = () => {
    if (!window.confirm("¿Cerrar el local? Los pedidos preparados pasarán a «No recogido».")) return; // RN-08
    enviar(async () => {
      const { no_recogidos } = await cerrarLocal(accessToken);
      return `Local cerrado. Pedidos marcados como no recogidos: ${no_recogidos}.`;
    });
  };

  const marcar = (id, si) => setMarcados((actual) => (si ? [...actual, id] : actual.filter((x) => x !== id)));

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        <h1 className="cocina__titulo">Local</h1>
        <EstadoLocal abierto={local?.local_abierto} />

        {aviso && <Aviso tipo={aviso.tipo}>{aviso.texto}</Aviso>}
        {error && (
          <>
            <Aviso tipo="error">{error}</Aviso>
            <Boton type="button" onClick={() => setIntento((n) => n + 1)}>Reintentar</Boton>
          </>
        )}
        {!local && !error && <p className="pagina__estado">Cargando…</p>}

        {local?.local_abierto && (
          <>
            <p className="cocina__dato">Pedidos sin terminar: {local.sin_terminar}. Preparados sin recoger: {local.preparados}.</p>
            <Boton type="button" disabled={enviando} onClick={cerrar}>Cerrar el local</Boton>
          </>
        )}

        {local && !local.local_abierto && (
          <>
            {local.platos_deshabilitados.length > 0 ? (
              <fieldset className="cocina__deshabilitados">
                <legend>Platos deshabilitados (marca los que vuelven a estar disponibles)</legend>
                {local.platos_deshabilitados.map((plato) => ( // RN-09
                  <label className="cocina__opcion" key={plato.id}>
                    <input type="checkbox" checked={marcados.includes(plato.id)}
                      onChange={(e) => marcar(plato.id, e.target.checked)} />
                    {plato.nombre}
                  </label>
                ))}
              </fieldset>
            ) : (
              <p className="cocina__dato">No hay platos deshabilitados.</p>
            )}
            <Boton type="button" disabled={enviando} onClick={abrir}>Abrir el local</Boton>
          </>
        )}
      </Pagina>
    </>
  );
}
