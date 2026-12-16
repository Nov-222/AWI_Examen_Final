"""Cliente de Google y GitHub. Solo habla con los proveedores; no toca la base de datos."""
from dataclasses import dataclass
from urllib.parse import urlencode

import requests
from django.conf import settings

TIMEOUT = 10
PROVEEDORES = ("google", "github")


class OAuthError(Exception):
    pass


@dataclass
class PerfilExterno:
    id_proveedor: str
    email: str
    email_verificado: bool
    nombre: str
    apellido: str


def redirect_uri(proveedor):
    return f"{settings.BACKEND_PUBLIC_URL}/api/auth/oauth/{proveedor}/callback"


def url_autorizacion(proveedor, state):
    cfg = settings.OAUTH[proveedor]
    if proveedor == "google":
        base = "https://accounts.google.com/o/oauth2/v2/auth"
        params = {"client_id": cfg["client_id"], "redirect_uri": redirect_uri(proveedor), "response_type": "code",
                  "scope": "openid email profile", "state": state}
    else:
        base = "https://github.com/login/oauth/authorize"
        params = {"client_id": cfg["client_id"], "redirect_uri": redirect_uri(proveedor),
                  "scope": "user:email", "state": state}
    return f"{base}?{urlencode(params)}"


def _partir_nombre(completo):
    partes = (completo or "").split()
    return (partes[0] if partes else ""), " ".join(partes[1:])


def obtener_perfil(proveedor, codigo):
    """Canjea el codigo de OAuth y devuelve el perfil con el correo y si esta verificado."""
    cfg = settings.OAUTH[proveedor]
    try:
        if proveedor == "google":
            r = requests.post("https://oauth2.googleapis.com/token", timeout=TIMEOUT, data={
                "code": codigo, "client_id": cfg["client_id"], "client_secret": cfg["client_secret"],
                "redirect_uri": redirect_uri(proveedor), "grant_type": "authorization_code"})
            r.raise_for_status()
            acceso = r.json()["access_token"]
            u = requests.get("https://openidconnect.googleapis.com/v1/userinfo", timeout=TIMEOUT,
                             headers={"Authorization": f"Bearer {acceso}"})
            u.raise_for_status()
            d = u.json()
            return PerfilExterno(str(d["sub"]), d.get("email", ""), bool(d.get("email_verified")),
                                 d.get("given_name", ""), d.get("family_name", ""))
        r = requests.post("https://github.com/login/oauth/access_token", timeout=TIMEOUT,
                          headers={"Accept": "application/json"}, data={
                              "code": codigo, "client_id": cfg["client_id"], "client_secret": cfg["client_secret"],
                              "redirect_uri": redirect_uri(proveedor)})
        r.raise_for_status()
        acceso = r.json()["access_token"]
        h = {"Authorization": f"Bearer {acceso}", "Accept": "application/vnd.github+json"}
        u = requests.get("https://api.github.com/user", timeout=TIMEOUT, headers=h)
        u.raise_for_status()
        e = requests.get("https://api.github.com/user/emails", timeout=TIMEOUT, headers=h)
        e.raise_for_status()
        # Solo cuenta un correo principal y verificado (permiso user:email).
        correo = next((x for x in e.json() if x.get("primary") and x.get("verified")), None)
        nombre, apellido = _partir_nombre(u.json().get("name"))
        return PerfilExterno(str(u.json()["id"]), correo["email"] if correo else "", correo is not None, nombre, apellido)
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise OAuthError(str(exc))
