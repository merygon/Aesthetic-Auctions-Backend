from rest_framework import generics, status, viewsets
from rest_framework.response import Response
from django.db.models import Q
from .models import Auction, Bid, Category, Comment, Rating
from .serializers import AuctionListSerializer, AuctionDetailSerializer, AuctionCreateSerializer, BidSerializer, CategoryListSerializer, CategoryDetailSerializer, CommentSerializer, RatingSerializer
from rest_framework import status
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView 
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly 
from rest_framework.exceptions import NotFound
from .permissions import IsOwnerOrAdmin 
from django.http import Http404
from django.db.models import Avg
from rest_framework.pagination import PageNumberPagination

# GET y POST
class AuctionListCreate(generics.ListCreateAPIView):
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]  # Cualquier usuario puede listar subastas
        return [IsAuthenticated()]
    
    queryset = Auction.objects.all() # Listar todas las subastas
    
    def get_queryset(self): # incluir ?texto=algo&precioMin=100, etc., para devolver resultados filtrados
        queryset = Auction.objects.all() # referencia al modelo Auction
        search = self.request.query_params.get('search', None) 
        texto = self.request.query_params.get('texto')
        precio_min = self.request.query_params.get('precioMin')
        precio_max = self.request.query_params.get('precioMax')
        category = self.request.query_params.get('category')
        status = self.request.query_params.get('status')
        rating_min = self.request.query_params.get('ratingMin')
        rating_max = self.request.query_params.get('ratingMax')

        if status:
            if status not in ['open', 'closed']:
                raise ValidationError(
                    {"status": "El estado debe ser 'open' o 'closed'."},
                    code=status.HTTP_400_BAD_REQUEST
                )
            queryset = queryset.filter(status=status)

        if search and len(search) < 3: 
            raise ValidationError( 
            {"search": "Search query must be at least 3 characters long."}, 
            code=status.HTTP_400_BAD_REQUEST 
            ) 
        if search: 
            queryset =  queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            ) 
        if texto:
            # filtra si el texto está en title o description
            queryset = queryset.filter(
                Q(title__icontains=texto) | Q(description__icontains=texto)
            )
        if precio_min:
            if float(precio_min) <= 0:
                raise ValidationError(
                {"precioMin": "El precio mínimo debe ser un número mayor que 0."},
                code=status.HTTP_400_BAD_REQUEST
                )
        if precio_max:        
            if float(precio_max) <= 0:
                raise ValidationError(
                {"precioMin": "El precio máximo debe ser un número mayor que 0."},
                code=status.HTTP_400_BAD_REQUEST
                )
        if precio_min and precio_max:
            if precio_max <= precio_min:
                raise ValidationError(
                    {"precio": "El precio máximo debe ser mayor que el precio mínimo."},
                    code=status.HTTP_400_BAD_REQUEST
                )
            queryset = queryset.filter(price__range=(precio_min, precio_max))
        elif precio_min:
            queryset = queryset.filter(price__gte=precio_min)
        elif precio_max:
            queryset = queryset.filter(price__lte=precio_max)
                
        if category:
            if category.isdigit():
                queryset = queryset.filter(category_id=category)
            else:
                # Comprobamos si existe alguna categoría cuyo nombre contenga el texto
                if not Category.objects.filter(name__icontains=category).exists():
                    raise ValidationError(
                        {"category": "No se encontró ninguna categoría con ese nombre."},
                        code=status.HTTP_400_BAD_REQUEST
                    )
                queryset = queryset.filter(category__name__icontains=category)

        if rating_min:
            if float(rating_min) < 1 or float(rating_min) > 5:
                raise ValidationError(
                    {"ratingMin": "El rating mínimo debe ser un número entre 1 y 5."},
                    code=status.HTTP_400_BAD_REQUEST
                )
            queryset = queryset.annotate(avg_rating=Avg('ratings__value')).filter(avg_rating__gte=rating_min)
        
        if rating_max:
            if float(rating_max) < 1 or float(rating_max) > 5:
                raise ValidationError(
                    {"ratingMin": "El rating mínimo debe ser un número entre 1 y 5."},
                    code=status.HTTP_400_BAD_REQUEST
                )
            queryset = queryset.annotate(avg_rating=Avg('ratings__value')).filter(avg_rating__lte=rating_max)
        
        if rating_min and rating_max:
            if float(rating_max) < float(rating_min):
                raise ValidationError(
                    {"rating": "El rating máximo debe ser mayor que el rating mínimo."},
                    code=status.HTTP_400_BAD_REQUEST
                )
        return queryset
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AuctionCreateSerializer # Post
        return AuctionListSerializer # Get
    
    #serializer_class = AuctionListSerializer
    def perform_create(self, serializer):
        serializer.save(auctioneer=self.request.user)

    def post(self, request, *args, **kwargs):
        request.data['auctioneer'] = request.user.id  # Asignar el usuario autenticado como subastador
        serializer = AuctionCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(auctioneer=self.request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# GET, PUT y DELETE
class AuctionDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsOwnerOrAdmin] 
    queryset = Auction.objects.all()
    serializer_class = AuctionDetailSerializer # operar sobre el modelo Auction edicion de subasta especifica

    def get_object(self): # personalizar la recuperación de un objeto
        try:
            auction = super().get_object()
        except Http404: # control error 404
            raise NotFound("La subasta que buscas no existe.")
        # Si la fecha de cierre ya pasó, actualiza el estado a closed
        if auction.closing_date < timezone.now() and auction.status != 'closed':
            auction.status = 'closed'
            auction.save(update_fields=['status'])
        return auction

# PUJAS
# GET y POST
class UserBidListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BidSerializer 

    def get_queryset(self):
        return Bid.objects.filter(bidder=self.request.user)


class BidList(generics.ListCreateAPIView): 
    serializer_class = BidSerializer # Listar y crear pujas

    def get_queryset(self):
        auction_id = self.kwargs['pk']
        return Bid.objects.filter(auction_id=auction_id) # filtrar pujas por subasta

    def perform_create(self, serializer): # logica validación crear puja
        auction_id = self.kwargs['pk']
        auction = Auction.objects.get(pk=auction_id)

        if auction.status == 'closed' or auction.closing_date < timezone.now():
            raise ValidationError("La subasta está cerrada; no se puede pujar.")

        highest = Bid.objects.filter(auction=auction).order_by('-bid_price').first()
        minRequired = highest.bid_price if highest else auction.price
        if serializer.validated_data.get('bid_price') <= minRequired:
            raise ValidationError("La puja debe ser mayor que el valor actual (la puja máxima o el precio inicial).")

        serializer.save(auction=auction, bidder=self.request.user) # Guardar la puja con la subasta correspondiente
    
    def post(self, request, *args, **kwargs):
        request.data['bidder'] = request.user.id  # Asignar el usuario autenticado como pujador
        request.data['auction'] = self.kwargs['pk']  # Asignar la subasta desde la URL
        serializer = BidSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(auction=Auction.objects.get(pk=self.kwargs['pk']), bidder=self.request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# GET, PUT y DELETE
class BidDetail(generics.RetrieveUpdateDestroyAPIView): # Operar sobre una puja específica permite recuperar, actualizar o eliminar una puja individual
    # queryset = Bid.objects.all()
    lookup_field = 'id'            # El campo real en el modelo
    lookup_url_kwarg = 'bid_pk'
    serializer_class = BidSerializer
    
    def get_queryset(self):
        auction_id = self.kwargs['pk']
        return Bid.objects.filter(auction_id=auction_id)

# Categories
class CategoryList(generics.ListCreateAPIView):
    permission_classes = [AllowAny]
    queryset = Category.objects.all()
    serializer_class = CategoryListSerializer

class CategoryDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategoryDetailSerializer

# Users
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100

class UserAuctionListView(generics.ListAPIView): 
    permission_classes = [IsAuthenticated] 
    serializer_class = AuctionListSerializer
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        return Auction.objects.filter(auctioneer=self.request.user)

# comments
class CommentListCreateView(generics.ListCreateAPIView): # listar, crear, actualizar y borrar comentarios de una subasta concreta.
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        auction_id = self.kwargs['pk']
        return Comment.objects.filter(auction_id=auction_id) 

    def perform_create(self, serializer): 
        auction_id = self.kwargs['pk']
        auction = Auction.objects.get(pk=auction_id)

        if auction.status == 'closed' or auction.closing_date < timezone.now():
            raise ValidationError("La subasta está cerrada; no se puede comentar.")

        serializer.save(auction=auction, user=self.request.user) # Guardar la puja con la subasta correspondiente

# GET, PUT y DELETE
class CommentDetail(generics.RetrieveUpdateDestroyAPIView): 
    # queryset = Bid.objects.all()
    lookup_field = 'id'            # El campo real en el modelo
    lookup_url_kwarg = 'comment_pk'
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    def get_queryset(self):
        auction_id = self.kwargs['pk']
        return Comment.objects.filter(auction_id=auction_id)
    
# POST Rating
class RatingListCreateView(generics.ListCreateAPIView): # listar, crear, actualizar y borrar comentarios de una subasta concreta.
    serializer_class = RatingSerializer 
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        auction_id = self.kwargs['pk']
        return Rating.objects.filter(auction_id=auction_id) 

    def perform_create(self, serializer): 
        auction_id = self.kwargs['pk']
        auction = Auction.objects.get(pk=auction_id)

        if auction.status == 'closed' or auction.closing_date < timezone.now():
            raise ValidationError("La subasta está cerrada; no se puede comentar.")

        serializer.save(auction=auction, user=self.request.user) 

# GET, PUT y DELETE
class RatingDetail(generics.RetrieveUpdateDestroyAPIView): 
    lookup_field = 'id'           
    lookup_url_kwarg = 'rating_pk'
    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    def get_queryset(self):
        auction_id = self.kwargs['pk']
        return Rating.objects.filter(auction_id=auction_id)
    def perform_update(self, serializer):
        auction = serializer.instance.auction
        if auction.status == 'closed' or auction.closing_date < timezone.now():
            raise ValidationError("La subasta está cerrada; no se puede actualizar la valoración.")
        serializer.save()
    
class UserRatingView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RatingSerializer

    def get_object(self):
        auction_id = self.kwargs['pk']
        user = self.request.user
        try:
            rating = Rating.objects.get(auction_id=auction_id, user=user)
            return rating
        except Rating.DoesNotExist:
            return None
        
    def get(self, request, *args, **kwargs):
        rating = self.get_object()
        if rating is None:
            return Response({'id': None, 'value': None}, status=status.HTTP_200_OK)
        serializer = self.get_serializer(rating)
        return Response({'id': serializer.data['id'], 'value': serializer.data['value']}, status=status.HTTP_200_OK)