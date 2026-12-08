from django.views.generic import View
from django.http import HttpResponse, HttpResponseBadRequest, Http404
from django.conf import settings
import requests
import logging

from arches.app.utils.permission_backend import user_can_read_map_layers

logger = logging.getLogger(__name__)


class PorticoBasemaps(View):
    LAYERS = {
        "leisure": ("Leisure_3857", "290d5beb-a49e-4c54-80c1-f6f9a04d1e9d"),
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

        api_key = getattr(settings, "OS_API_KEY", None)
        if not api_key:
            logger.warning("OS_API_KEY is not set.")
            return HttpResponse(status=503)

        try:
            url = f"https://api.os.uk/maps/raster/v1/zxy/{os_layer}/{z}/{x}/{y}.png"
            headers = {"key": api_key}

            response = requests.get(
                url,
                headers=headers,
                timeout=10,
            )

        except requests.RequestException:
            return HttpResponse(status=503)

        if response.status_code != 200:
            return HttpResponse(status=response.status_code)
        return HttpResponse(response.content, content_type="image/png")
