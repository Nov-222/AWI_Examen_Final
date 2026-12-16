import { Navigate, Route, Routes } from "react-router-dom";
import RutaProtegida from "./RutaProtegida.jsx";

// Reune las rutas de cada archivo modulos/*Rutas.jsx. Para agregar una HU se crea su archivo; aqui no se edita nada.
// Cada archivo exporta una lista de { path, element, protegida?, roles? }.
const modulos = import.meta.glob("./modulos/*Rutas.jsx", { eager: true });
const rutas = Object.values(modulos).flatMap((m) => m.default);

export default function AppRutas() {
  return (
    <Routes>
      {rutas.map(({ path, element, protegida, roles }) => (
        <Route
          key={path}
          path={path}
          element={protegida ? <RutaProtegida roles={roles}>{element}</RutaProtegida> : element}
        />
      ))}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
