import Ingreso from "../../paginas/login/Ingreso.jsx";
import RetornoOauth from "../../paginas/login/RetornoOauth.jsx";

export default [
  { path: "/ingreso", element: <Ingreso /> },
  { path: "/auth/callback", element: <RetornoOauth /> },
];
