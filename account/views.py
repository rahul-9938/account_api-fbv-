from rest_framework import status, exceptions
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import api_view,permission_classes,authentication_classes
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password

from django.utils import timezone
from datetime import timedelta

from .serializer import RegisterSerializer
from .models import User, UserToken
from .authentication import create_access_token,create_refresh_token,decode_refresh_token,JWTauthentication





@api_view(["POST"])
def create_register_api(request):
    name = request.data.get("name")
    email = request.data.get("email")
    password = request.data.get("password")
    user_type = request.data.get("user_type")

    if not all([name, email, password, user_type]):
        return Response({"Message": "Please fill up all the fields"}, status=400)
    
    # check email uniq or not
    if User.objects.filter(email=email).exists():
        return Response({"Message": "This Email is already registerd"}, status=400)
    
    user_created = User(
            name = name,
            email = email,
            password= make_password(password),
            user_type = user_type
        )
    user_created.save()
    
    response_data = {
    "message": "User created successfully",
    "user": RegisterSerializer(user_created).data  # secure output
    }
    return Response(response_data, status=201)



@api_view(['POST'])
def user_login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    if not email or not password:
        return Response({"message": "Email and password are required"}, status=400)

    user = User.objects.filter(email=email).first()

    if user is None or not user.check_password(password):
        raise exceptions.AuthenticationFailed('Invalid Credentials')

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    # Save refresh token in DB
    UserToken.objects.create(
        user=user,
        tokens=refresh_token,
        expired_at=timezone.now() + timedelta(days=7)
    )

    # Set token in cookie
    response = Response(status=200)
    response.set_cookie(key="refresh_token",value=refresh_token, httponly=True)

    # Send response
    response.data = {
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "name": user.name,
        "email": user.email,
        "user_type": user.user_type 
        }
    return response


@api_view(['get'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTauthentication])
def user_api(request):
    user = request.user
    serializer = RegisterSerializer(user)
    return Response({
        "user" : serializer.data
    })


#Generate new access token and refresh token using old access and refrsh token
@api_view(['POST'])
def refresh_view_check(request):
    refresh_token = request.data.get('refresh_token') or request.COOKIES.get('refresh_token')

    if not refresh_token:
        return Response({"message":"Refresh token not provided"}, status=400)
    
    try:
        user_id = decode_refresh_token(refresh_token)
        user = User.objects.get(id=user_id)

        token_obj =UserToken.objects.filter(
            user = user,
            tokens = refresh_token,
            expired_at__gt = timezone.now()
        ).first()

        if not token_obj:
            return Response({"Message" : "Invalid token or expired refresh token"}, status=400)
    except User.DoesNotExist:
        return Response({"Message" : "Invalid User!!"}, status=400)
    except Exception as e:
        return Response({'error': f'Invalid token: {str(e)}'}, status=401)
    
    token_obj.delete()

    new_access_token = create_access_token(user.id)
    new_refresh_token = create_refresh_token(user.id)

    UserToken.objects.create(
        user = user,
        tokens = new_refresh_token,
        expired_at = timezone.now()+timedelta(days=7)
    )

    response = Response({
        'user' : RegisterSerializer(user).data,
        'access_token' : new_access_token,
        'refresh_token' : new_refresh_token

    })
    response.set_cookie(key="refresh_token", value=new_refresh_token, httponly=True)
    return response


# for logout
@api_view(['POST'])
@csrf_exempt
def user_logout(request):
    refresh_token = request.data.get("refresh_token") or request.COOKIES.get("refresh_token")

    if not refresh_token:
        return Response({"Message": "Token missing"}, status=400)
    
    token_obj = UserToken.objects.filter(tokens=refresh_token).first()
    
    if not token_obj:
        return Response({"detail": "Invalid or already logged out"}, status=401)
    
    UserToken.objects.filter(tokens=refresh_token).delete()

    response = Response({"message" : "Logout Successfull"}, status=200)
    response.delete_cookie(key="refresh_token")

    return response
