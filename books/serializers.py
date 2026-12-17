from rest_framework import serializers
from .models import Author, Genre, Book, Review


class AuthorSerializer(serializers.ModelSerializer):

    class Meta:
        model = Author
        fields = '__all__'


class GenreSerializer(serializers.ModelSerializer):

    class Meta:
        model = Genre
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):

    author_name = serializers.CharField(
        source='author.name',
        read_only=True
    )

    genre_name = serializers.CharField(
        source='genre.name',
        read_only=True
    )

    selling_price = serializers.DecimalField(
        source='get_discount_price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Book
        fields = '__all__'

        read_only_fields = [
            'average_rating',
            'total_reviews',
            'created_at',
            'updated_at'
        ]

    def validate(self, attrs):

        price = attrs.get(
            'price',
            getattr(self.instance, 'price', None)
        )

        discount = attrs.get(
            'discount_price',
            getattr(self.instance, 'discount_price', None)
        )

        if discount is not None and price is not None:
            if discount > price:
                raise serializers.ValidationError({
                    'discount_price':
                    'Discount price cannot exceed original price.'
                })

        return attrs


class ReviewSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    class Meta:
        model = Review

        fields = [
            'id',
            'book',
            'username',
            'rating',
            'comment',
            'created_at'
        ]