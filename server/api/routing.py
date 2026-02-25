from django.urls import re_path
from .consumers.main_react_consumer import MainReactConsumer

websocket_urlpatterns = [
    re_path(r'ws/connect/?$', MainReactConsumer.as_asgi()),
]