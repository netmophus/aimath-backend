FROM nginxinc/nginx-unprivileged:1.27-alpine
USER root
RUN addgroup -g 1500 fahimta 2>/dev/null || true
COPY nginx.conf /etc/nginx/nginx.conf
USER 101
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1:8080/healthz || exit 1
