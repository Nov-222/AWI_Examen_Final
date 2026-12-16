import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { SesionProvider } from "./contextos/SesionContexto.jsx";
import AppRutas from "./rutas/AppRutas.jsx";
import "./estilos/index.css";

// Sin StrictMode: el codigo de OAuth es de un solo uso y no puede canjearse dos veces.
createRoot(document.getElementById("raiz")).render(
  <BrowserRouter>
    <SesionProvider>
      <AppRutas />
    </SesionProvider>
  </BrowserRouter>
);
