# Seguridad

Si encuentras un fallo que ponga en riesgo a quien usa TitanCut, no lo publiques en Issues. Avisa en privado desde la pestaña **Security → Report a vulnerability**.

Cuenta qué versión usas, qué pasa y cómo repetirlo. Solo se arregla la última versión.

## Qué está protegido

- El servidor interno solo escucha en `127.0.0.1` y exige una llave nueva en cada arranque.
- Rechaza otras webs (CSRF, DNS rebinding, clickjacking) y rutas fuera de sus carpetas.
- FFmpeg solo puede abrir archivos locales con formatos de vídeo, audio o imagen.
- Los ajustes se validan antes de llegar a FFmpeg.

## Qué no

- Un programa malicioso que ya se esté ejecutando con tu usuario puede leer tus archivos, con o sin TitanCut.
- El instalador no lleva firma digital de pago. Descárgalo solo desde este repositorio.
