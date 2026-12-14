from django.views.generic import View
from django.http import HttpResponse, HttpResponseBadRequest, Http404
from django.conf import settings
import requests
import logging

from arches.app.utils.permission_backend import user_can_read_map_layers

logger = logging.getLogger(__name__)


class PorticoBasemaps(View):
    LAYERS = {
        "leisure": ("Leisure_27700", "290d5beb-a49e-4c54-80c1-f6f9a04d1e9d"),
        "outdoor": ("Outdoor_3857", "18ff606e-9a02-4dfe-b70f-58cae1c80a83"),
        "light": ("Light_3857", "1a659606-d98d-421f-8bdf-968e0b194c3e"),
        "road": ("Road_3857", "c00bb9af-ed8e-4c59-bff4-a79972b31aaf"),
    }

    def get(self, request, layer, z, x, y):
        if layer not in self.LAYERS:
            return HttpResponseBadRequest("Invalid layer")
        os_layer, maplayerid = self.LAYERS[layer]

        readable = {str(ml.maplayerid) for ml in user_can_read_map_layers(request.user)}
        if maplayerid not in readable:
            raise Http404()

        if layer == "leisure":
            geoserver_url = getattr(settings, "GEOSERVER_URL", None)
            workspace = getattr(settings, "GEOSERVER_BASEMAP_WORKSPACE", None)
            user = getattr(settings, "GEOSERVER_USER", None)
            password = getattr(settings, "GEOSERVER_PASSWORD", None)
            if not all((geoserver_url, workspace, user, password)):
                logger.warning(
                    "GEOSERVER_URL, GEOSERVER_BASEMAP_WORKSPACE, GEOSERVER_USER "
                    "or GEOSERVER_PASSWORD is not set."
                )
                return HttpResponse(status=503)

            url = f"{geoserver_url.rstrip('/')}/gwc/service/wmts"
            params = {
                "SERVICE": "WMTS",
                "REQUEST": "GetTile",
                "VERSION": "1.0.0",
                "LAYER": f"{workspace}:{os_layer}",
                "STYLE": "",
                "TILEMATRIXSET": "EPSG:900913",
                "TILEMATRIX": f"EPSG:900913:{z}",
                "TILECOL": x,
                "TILEROW": y,
                "FORMAT": "image/png",
            }

            headers = {}
            auth = (user, password)
            timeout = 30
        else:
            api_key = getattr(settings, "OS_API_KEY", None)
            if not api_key:
                logger.warning("OS_API_KEY is not set.")
                return HttpResponse(status=503)

            url = f"https://api.os.uk/maps/raster/v1/zxy/{os_layer}/{z}/{x}/{y}.png"
            params = None
            headers = {"key": api_key}
            auth = None
            timeout = 10

        try:
            response = requests.get(
                url,
                params=params,
                headers=headers,
                auth=auth,
                timeout=timeout,
            )

        except requests.RequestException:
            return HttpResponse(status=503)

        content_type = response.headers.get("Content-Type", "")
        if response.status_code == 200 and content_type.startswith("image/"):
            return HttpResponse(response.content, content_type=content_type)

        if layer == "leisure":
            if response.status_code == 400 and "TileOutOfRange" in response.text:
                return HttpResponse(status=404)

            logger.warning(
                "GeoServer returned %s (%s) for %s tile %s/%s/%s",
                response.status_code,
                content_type,
                os_layer,
                z,
                x,
                y,
            )
            return HttpResponse(status=502)

        if response.status_code == 200:
            return HttpResponse(status=502)
        return HttpResponse(status=response.status_code)
