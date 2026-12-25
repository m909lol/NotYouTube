from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import Video
from .serializers import VideoSerializer

class VideoListCreateView(generics.ListCreateAPIView):
  queryset = Video.objects.all()
  serializer_class = VideoSerializer

  parser_classes = [
    MultiPartParser,
    FormParser,
    JSONParser,
]