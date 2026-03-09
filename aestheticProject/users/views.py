from rest_framework import status, generics 
from rest_framework.response import Response 
from rest_framework_simplejwt.tokens import RefreshToken 
from .models import CustomUser 
from .serializers import UserSerializer, ChangePasswordSerializer 
from rest_framework.exceptions import ValidationError 
from django.contrib.auth.password_validation import validate_password  
from rest_framework import status, generics 
from rest_framework.views import APIView 
from rest_framework.response import Response 
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser 
 
class UserRegisterView(generics.CreateAPIView): 
    permission_classes = [AllowAny] 
    queryset = CustomUser.objects.all() 
    serializer_class = UserSerializer 
 
    def create(self, request, *args, **kwargs): 
        serializer = self.get_serializer(data=request.data) 
        if serializer.is_valid(): 
            user = serializer.save() 
            refresh = RefreshToken.for_user(user) 
            return Response({ 
                'user': serializer.data, 
                'access': str(refresh.access_token), 
                'refresh': str(refresh), 
            }, status=status.HTTP_201_CREATED) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 
 
class UserListView(generics.ListAPIView): 
    permission_classes = [IsAdminUser] 
    serializer_class = UserSerializer 
    queryset = CustomUser.objects.all() 
 
class UserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView): 
    permission_classes = [IsAdminUser]
    serializer_class = UserSerializer 
    queryset = CustomUser.objects.all() 

class LogoutView(APIView): 
    permission_classes = [IsAuthenticated] 
    def post(self, request): 
        """Realiza el logout eliminando el RefreshToken (revocar)""" 
        try: 
            # Obtenemos el RefreshToken del request  
            #Se esperan que esté en el header Authorization 
            refresh_token = request.data.get('refresh', None) 
            if not refresh_token: 
                return Response({"detail": "No refresh token provided."}, status=status.HTTP_400_BAD_REQUEST) 
 
            # Revocar el RefreshToken 
            token = RefreshToken(refresh_token) 
            token.blacklist()   
            return Response({"detail": "Logout successful"}, status=status.HTTP_205_RESET_CONTENT) 
 
        except Exception as e: 
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST) 

 
class UserProfileView(APIView): 
    permission_classes = [IsAuthenticated] 
    def get(self, request): 
        serializer = UserSerializer(request.user) 
        return Response(serializer.data) 
 
    def patch(self, request): 
        serializer = UserSerializer(request.user, data=request.data, partial=True) 
        if serializer.is_valid(): 
            serializer.save() 
            return Response(serializer.data) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 
 
    def delete(self, request): 
        user = request.user 
        user.delete() 
        return Response(status=status.HTTP_204_NO_CONTENT)
    
class ChangePasswordView(APIView): 
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            old_password = serializer.validated_data.get("old_password")
            new_password = serializer.validated_data.get("new_password")
            
            if not user.check_password(old_password):
                return Response(
                    {"success": False, "message": "La contraseña actual no es correcta."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            try:
                # Validamos la nueva contraseña con las políticas de Django
                validate_password(new_password, user)
            except ValidationError as e:
                return Response(
                    {"success": False, "message": e.messages},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                user.set_password(new_password)
                user.save()
                return Response(
                    {"success": True, "detail": "Contraseña cambiada exitosamente."},
                    status=status.HTTP_200_OK
                )
            except Exception as e:
                # Capturamos cualquier otro error y lo devolvemos como 500
                return Response(
                    {"success": False, "message": str(e)},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)