from rest_framework.generics import CreateAPIView

from users.serializers import RegisterSerializer


class RegisterCreateView(CreateAPIView):
    serializer_class = RegisterSerializer
