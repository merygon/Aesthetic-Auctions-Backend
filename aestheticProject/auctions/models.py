from django.db import models 
from django.utils import timezone
from django.core.validators import MinValueValidator 
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import CustomUser 

class Auction(models.Model):
    title = models.CharField(max_length=150) 
    description = models.TextField() 
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)]) 
    creation_date = models.DateTimeField(auto_now_add=True)      
    closing_date = models.DateTimeField() 
    stock = models.IntegerField(validators=[MinValueValidator(1)]) 
    brand = models.CharField(max_length=100) 
    # rating = models.DecimalField(max_digits=3, decimal_places=2, validators=[MinValueValidator(1), MaxValueValidator(5)])  
    thumbnail = models.URLField(max_length=500) 
    status = models.CharField(max_length=10, choices=[('open', 'Abierta'), ('closed', 'Cerrada')], default='open')
    category = models.ForeignKey('Category', on_delete=models.CASCADE, related_name='auctions')
    auctioneer = models.ForeignKey(CustomUser, related_name='auctions', on_delete=models.CASCADE) 
    
    class Meta:
        ordering = ('-id',)

    def __str__(self):
        return self.title


# pujas
class Bid(models.Model):
    auction = models.ForeignKey(Auction, related_name='bids', on_delete=models.CASCADE)
    bid_price = models.DecimalField(max_digits=10, decimal_places=2)
    creation_date = models.DateTimeField(auto_now_add=True)
    bidder = models.CharField(max_length=100)

    class Meta:
        ordering = ('-bid_price',)

    def __str__(self):
        return f"Puja de {self.bidder} por {self.bid_price} $ en {self.auction.title}"
    
# Categorías
class Category(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ('id',)
    
    def __str__(self):
        return self.name

# Comentario
class Comment(models.Model):
    auction = models.ForeignKey(Auction, related_name='comments', on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, related_name='comments', on_delete=models.CASCADE) 
    title = models.CharField(max_length=150)
    text  = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f"Comentario de {self.user} en {self.auction.title}"
    
# Ratings
class Rating(models.Model):
    auction = models.ForeignKey(Auction, related_name='ratings', on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, related_name='ratings', on_delete=models.CASCADE)
    value = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)
        unique_together = ('auction', 'user')
    
    def __str__(self):
        return f"Rating de {self.user} en {self.auction.title}"
