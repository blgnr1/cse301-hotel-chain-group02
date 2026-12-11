# CSE 301 Database Management - Fall 2026 - Group02
# Members: Emre Ayan (230610049), Duha Tutal (230610012), Kerem Bilginer (230610014),
#          Emirhan Coban (230610001), Kardelen Bayraktar (230610053)
FROM php:8.2-apache

RUN docker-php-ext-install pdo pdo_mysql mysqli

RUN a2enmod rewrite

WORKDIR /var/www/html
COPY app/ /var/www/html/

RUN sed -i 's!/var/www/html!/var/www/html/public!g' /etc/apache2/sites-available/000-default.conf \
    && sed -i 's!/var/www/!/var/www/html/public!g' /etc/apache2/apache2.conf
