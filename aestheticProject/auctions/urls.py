from django.urls import path
from . import views
from .views import UserBidListView, CategoryList, CategoryDetail, AuctionListCreate, AuctionDetail, BidList, BidDetail, UserAuctionListView, CommentListCreateView, CommentDetail, RatingListCreateView, RatingDetail

urlpatterns = [
    # subastas
    path('', views.AuctionListCreate.as_view(), name='auction_list'), # GET y POST
    path('<int:pk>/', views.AuctionDetail.as_view(), name='auction-detail'), # GET, PUT y DELETE

    # pujas
    path('<int:pk>/pujas/', views.BidList.as_view(), name='bid-list'), # GET y POST
    path('<int:pk>/pujas/<int:bid_pk>/', views.BidDetail.as_view(), name='bid-detail'), # GET, PUT y DELETE

    # categorías
    path('categorias/', views.CategoryList.as_view(), name='category_list'), # GET y POST
    path('categorias/<int:pk>/', views.CategoryDetail.as_view(), name='category-detail'), # GET, PUT y DELETE

    # users
    path('users/', UserAuctionListView.as_view(), name='action-from-users'),
    path('mis-pujas/', UserBidListView.as_view(), name='user-bids-list'),

    # comments
    path('<int:pk>/comment/', views.CommentListCreateView.as_view(), name='comment-list'), # GET y POST
    path('<int:pk>/comment/<int:comment_pk>/', views.CommentDetail.as_view(), name='comment-detail'), # GET, PUT y DELETE

    # ratings
    path('<int:pk>/ratings/', views.RatingListCreateView.as_view(), name='rating-list'), # GET y POST
    path('<int:pk>/ratings/<int:rating_pk>/', views.RatingDetail.as_view(), name='rating-detail'), # GET, PUT y DELETE
    path('<int:pk>/ratings/user/', views.UserRatingView.as_view(), name='user-rating'),
]