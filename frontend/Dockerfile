FROM nginx:1.27-alpine
 
# Remove default config
RUN rm /etc/nginx/conf.d/default.conf
 
COPY src/ /usr/share/nginx/html/
COPY nginx.conf /etc/nginx/conf.d/default.conf
 
EXPOSE 80