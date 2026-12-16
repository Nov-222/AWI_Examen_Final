import CompletarPerfil from "../../paginas/registro/CompletarPerfil.jsx";
import Registro from "../../paginas/registro/Registro.jsx";

export default [
  { path: "/registro", element: <Registro /> },
  { path: "/completar-perfil", element: <CompletarPerfil />, protegida: true, roles: ["cliente"] },
];
