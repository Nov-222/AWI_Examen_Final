import { Link } from "react-router-dom";
import { useSesion } from "../../contextos/SesionContexto.jsx";
import { ROLES } from "../../configuracion/vistasPorRol.js";
import Aviso from "../../componentes/Aviso.jsx";
import Encabezado from "../../componentes/Encabezado.jsx";
import Pagina from "../../componentes/Pagina.jsx";

export default function Inicio() {
  const { usuario } = useSesion().sesion;
  const propios = ROLES.filter((r) => usuario.roles.includes(r.id)); // solo las vistas de sus roles

  return (
    <>
      <Encabezado usuario={usuario.nombre} />
      <Pagina>
        {!usuario.perfil_completo && <Aviso>Falta tu número de teléfono para poder hacer pedidos.</Aviso>}
        {propios.map((rol) => (
          <section className="roles" key={rol.id}>
            <h2 className="roles__titulo">{rol.titulo}</h2>
            <ul className="roles__lista">
              {rol.vistas.map((vista) => (
                vista.ruta ? (
                  <li key={vista.titulo}>
                    <Link className="roles__vista roles__vista--enlace" to={vista.ruta}>{vista.titulo}</Link>
                  </li>
                ) : (
                  <li className="roles__vista" key={vista}>{vista}</li>
                )
              ))}
            </ul>
          </section>
        ))}
      </Pagina>
    </>
  );
}

