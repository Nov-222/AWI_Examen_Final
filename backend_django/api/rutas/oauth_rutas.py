"""Rutas de Google y GitHub (HU-01)."""
from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpResponseRedirect
from django.urls import path

from ..comun import errores
from ..comun.http import metodo_y_errores
from ..servicios import oauth_servicio


@metodo_y_errores("GET")
def oauth_login(request, proveedor):
    return HttpResponseRedirect(oauth_servicio.iniciar_oauth(proveedor))


@metodo_y_errores("GET")
def oauth_callback(request, proveedor):
    destino = f"{settings.FRONTEND_URL}/auth/callback"
    codigo_proveedor, state = request.GET.get("code"), request.GET.get("state")
    if not codigo_proveedor or not state:
        return HttpResponseRedirect(f"{destino}?{urlencode({'error': errores.OAUTH_FALLIDO[0]})}")
    try:
        codigo = oauth_servicio.completar_oauth(proveedor, codigo_proveedor, state)
    except errores.ApiError as e:
        if e.status == 404:
            raise
        # Al navegador se le devuelve a React con el error; nunca el token.
        return HttpResponseRedirect(f"{destino}?{urlencode({'error': e.code})}")
    return HttpResponseRedirect(f"{destino}?{urlencode({'codigo': codigo})}")


urlpatterns = [
    path("auth/oauth/<str:proveedor>/login", oauth_login),
    path("auth/oauth/<str:proveedor>/callback", oauth_callback),
]
