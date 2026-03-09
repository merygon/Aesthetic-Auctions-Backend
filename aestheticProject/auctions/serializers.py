from rest_framework import serializers
from .models import Auction, Bid, Category, Comment, Rating
from rest_framework.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Avg

# creación de subastas
class AuctionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Auction
        fields = ['title', 'description', 'price', 'closing_date', 'stock', 'brand', 'thumbnail', 'status', 'category']
        # extra_kwargs = {
        #     'auctioneer': {'read_only': True}
        # }
    # validaciones
    def validate_closing_date(self, value): 
        if value <= timezone.now(): 
            raise serializers.ValidationError("Closing date must be greater now.") 
        
        if value < (timezone.now() + timezone.timedelta(days=15)):
            raise serializers.ValidationError("La fecha de cierre debe ser al menos 15 días mayor a la creación.")
    
        return value

class AuctionListSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    auctioneer = serializers.StringRelatedField()
    bid = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    highest_bid = serializers.SerializerMethodField()
    avg_rating = serializers.SerializerMethodField()

    class Meta:
        model = Auction
        fields = [
          'id', 'title', 'description', 'price', 'creation_date',
          'closing_date', 'stock', 'brand', 'thumbnail', 
          'status', 'category', 'auctioneer', 'bid', 'highest_bid', 'avg_rating'
        ]
        
    def validate_closing_date(self, value): 
        if value <= timezone.now(): 
            raise serializers.ValidationError("Closing date must be greater now.") 
        
        if value < (timezone.now() + timezone.timedelta(days=15)):
            raise serializers.ValidationError("La fecha de cierre debe ser al menos 15 días mayor a la creación.")
    
        return value

    def get_highest_bid(self, obj):
        highest = obj.bids.order_by('-bid_price').first()
        # Si no hay pujas, se puede retornar el precio inicial
        return highest.bid_price if highest else obj.price
    
    def get_avg_rating(self, obj):
        avg = obj.ratings.aggregate(Avg('value'))['value__avg']
        return round(avg, 2) if avg else 1.0

# recuperar, actualizar o eliminar una subasta (operaciones sobre un único recurso)         
class AuctionDetailSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    auctioneer = serializers.StringRelatedField(read_only=True)
    bid = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    avg_rating = serializers.SerializerMethodField()
    highest_bid = serializers.SerializerMethodField()

    class Meta:
        model = Auction
        fields = '__all__'

    def validate_closing_date(self, value): 
        if value <= timezone.now(): 
            raise serializers.ValidationError("Closing date must be greater now.") 
        
        if value < (timezone.now() + timezone.timedelta(days=15)):
            raise serializers.ValidationError("La fecha de cierre debe ser al menos 15 días mayor a la creación.")
    
        return value

    def get_highest_bid(self, obj):
        highest = obj.bids.order_by('-bid_price').first()
        # Si no hay pujas, se puede retornar el precio inicial
        return highest.bid_price if highest else obj.price
    
    def get_avg_rating(self, obj):
        avg = obj.ratings.aggregate(Avg('value'))['value__avg']
        return round(avg, 2) if avg else 1.0 # Valor por defecto si no hay ratingss
    
class BidSerializer(serializers.ModelSerializer):
    auction_id = serializers.IntegerField(source='auction.id', read_only=True)
    auction_title = serializers.CharField(source='auction.title', read_only=True)
    auction_closing_date = serializers.DateTimeField(source='auction.closing_date', read_only=True)
    auction_thumbnail = serializers.URLField(source='auction.thumbnail', read_only=True)
    auction = serializers.StringRelatedField(read_only=True)
    bidder = serializers.StringRelatedField(read_only=True)
    creation_date = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%SZ", read_only=True)
    
    class Meta:
        model = Bid
        fields = [
          'id', 'auction_id', 'auction_title', 'auction_closing_date', 'auction_thumbnail',
          'auction', 'bid_price', 'creation_date', 'bidder'
        ]
        read_only_fields = ['id', 'auction', 'bidder', 'creation_date']

class CategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']

class CategoryDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class CommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    created_at = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%SZ", read_only=True)
    updated_at = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%SZ", read_only=True)

    class Meta:
        model = Comment
        fields = [
            'id', 'auction', 'user',
            'title', 'text',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'auction', 'user', 'created_at', 'updated_at']

class RatingSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    created_at = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%SZ", read_only=True)
    updated_at = serializers.DateTimeField(format="%Y-%m-%dT%H:%M:%SZ", read_only=True)

    class Meta:
        model = Rating
        fields = [
            'id', 'auction', 'user', 'value', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'auction', 'user', 'created_at', 'updated_at']

    def validate_value(self, value):
        if value < 1 or value > 5:
            raise ValidationError("Rating must be between 1 and 5.")
        return value
    
    # validamos que el usuario solo puede calificar una vez cada subasta
    def valida(self, data):
        request = self.context.get('request')
        if request and request.method == 'POST':
            auction = data.get('auciton')
            user = request.user
            if Rating.objects.filter(auction=auction, user=user).exists():
                raise ValidationError("You have already rated this auction.")
        return data