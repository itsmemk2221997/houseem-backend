from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken
from users.models import User
from student.models import Student
from company.models import Company

def get_tokens_for_user(user):
    """Generate JWT tokens for user"""
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def get_user_details(user):
    """Get detailed user information based on user type"""
    user_data = {
        'user_id': user.id,
        'email': user.email,
        'user_type': user.user_type,
        'username': user.username,
        'date_joined': user.date_joined.isoformat(),
        'is_active': user.is_active,
    }
    
    # Add profile-specific data
    if user.user_type == 'student':
        try:
            student = user.student_profile
            user_data['profile'] = {
                'full_name': student.full_name,
            }
        except Student.DoesNotExist:
            user_data['profile'] = {}
    elif user.user_type == 'company':
        try:
            company = user.company_profile
            user_data['profile'] = {
                'company_name': company.company_name,
                'professional_email': company.professional_email,
            }
        except Company.DoesNotExist:
            user_data['profile'] = {}
    
    return user_data

class StudentSignupView(APIView):
    """
    Student signup with full_name, email, password, confirm_password
    Returns JWT tokens and detailed user information
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        data = request.data
        
        # Validate required fields
        required_fields = ['full_name', 'email', 'password', 'confirm_password']
        for field in required_fields:
            if field not in data:
                return Response({'error': f'{field} is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if passwords match
        if data['password'] != data['confirm_password']:
            return Response({'error': 'Passwords do not match'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already exists
        if User.objects.filter(email=data['email']).exists():
            return Response({'error': 'User with this email already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Create user
            user = User.objects.create(
                username=data['email'],
                email=data['email'],
                password=make_password(data['password']),
                user_type='student'
            )
            
            # Create student profile
            student = Student.objects.create(
                user=user,
                full_name=data['full_name']
            )
            
            tokens = get_tokens_for_user(user)
            user_details = get_user_details(user)
            
            return Response({
                'message': 'Student account created successfully',
                'tokens': tokens,
                'user': user_details
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CompanySignupView(APIView):
    """
    Company signup with company_name, professional_email, password, confirm_password
    Returns JWT tokens and detailed user information
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        data = request.data
        
        # Validate required fields
        required_fields = ['company_name', 'professional_email', 'password', 'confirm_password']
        for field in required_fields:
            if field not in data:
                return Response({'error': f'{field} is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if passwords match
        if data['password'] != data['confirm_password']:
            return Response({'error': 'Passwords do not match'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already exists
        if User.objects.filter(email=data['professional_email']).exists():
            return Response({'error': 'User with this email already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Create user
            user = User.objects.create(
                username=data['professional_email'],
                email=data['professional_email'],
                password=make_password(data['password']),
                user_type='company'
            )
            
            # Create company profile
            company = Company.objects.create(
                user=user,
                company_name=data['company_name'],
                professional_email=data['professional_email']
            )
            
            # Generate JWT tokens
            tokens = get_tokens_for_user(user)
            
            # Get detailed user information
            user_details = get_user_details(user)
            
            return Response({
                'message': 'Company account created successfully',
                'tokens': tokens,
                'user': user_details
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UserLoginView(APIView):
    """
    User login for both student and company
    Returns JWT tokens and detailed user information
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        data = request.data
        
        # Validate required fields
        required_fields = ['email', 'password']
        for field in required_fields:
            if field not in data:
                return Response({'error': f'{field} is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Authenticate user
        user = authenticate(username=data['email'], password=data['password'])
        
        if user is not None:
            # Generate JWT tokens
            tokens = get_tokens_for_user(user)
            
            # Get detailed user information
            user_details = get_user_details(user)
            
            return Response({
                'message': 'Login successful',
                'tokens': tokens,
                'user': user_details
            }, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class UserLogoutView(APIView):
    """
    User logout - Blacklist the refresh token
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Refresh token is required'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)

class TokenRefreshView(APIView):
    """
    Refresh JWT access token using refresh token
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                return Response({
                    'access': str(token.access_token),
                    'refresh': str(token)
                }, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Refresh token is required'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': 'Invalid refresh token'}, status=status.HTTP_400_BAD_REQUEST)

class UserProfileView(APIView):
    """
    Get current user profile (requires authentication)
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        user_details = get_user_details(user)
        
        return Response({
            'user': user_details
        }, status=status.HTTP_200_OK)