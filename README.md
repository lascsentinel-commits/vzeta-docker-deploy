# Examen Transversal – Tecnologías de Virtualización (DIY7111)

**Autor:** Dhani Amit Elgueta Ríos  
**Fecha:** Julio 2026  
**Caso:** VZeta – Despliegue con Docker Compose en AWS EC2

---

## 1. Justificación Técnica

### 1.1 Comparativa: Hipervisores vs Contenedores

| Aspecto | Hipervisores (VMware, Hyper-V) | Contenedores (Docker) |
|---------|--------------------------------|-----------------------|
| **Licenciamiento** | Licencias por socket/núcleo (costosas) | Código abierto (Apache 2.0) |
| **Instalación** | Sobre hardware bare-metal o con SO base | Sobre sistema operativo existente (Linux/Windows) |
| **Recursos** | Cada VM tiene su propio SO → alto consumo | Comparten el kernel del host → ligeros |
| **Arranque** | Minutos | Segundos |
| **Escalado** | Complejo y lento | Rápido mediante réplicas (Compose/K8s) |
| **Mantenimiento** | Actualizaciones de SO invitado, parches | Actualización de imágenes, reinicio rápido |

### 1.2 Propuesta de Nube: Pública, Privada o Híbrida

- **Nube pública (AWS):** Se eligió porque VZeta no requiere infraestructura propia, el pago por uso reduce costes iniciales y permite escalar según demanda.
- **Nube privada:** Descartada por el alto coste de hardware y mantenimiento interno.
- **Nube híbrida:** Podría ser una opción si VZeta tuviera datos sensibles que mantener on-premise, pero para este caso es suficiente con la nube pública.

**Conclusión:** Docker + Compose es la solución óptima dado que la empresa no permite Kubernetes. Ofrece simplicidad, portabilidad y persistencia con volúmenes. La instancia EC2 en AWS (nube pública) permite aprovechar la infraestructura sin inversión inicial.

---

## 2. Arquitectura de la Solución

```
Cliente (HTTP:80) → [mynginx_container] (NGINX Reverse Proxy)
                            ↓
                    [myapp_container] (Flask)
                            ↓
                    [db_container] (PostgreSQL)
                            ↑
                    Volumen persistente (postgres_data)
```

- **mynginx_container:** Recibe peticiones externas y las reenvía a la aplicación Flask.
- **myapp_container:** Aplicación Python/Flask que registra visitas en la BD.
- **db_container:** Base de datos PostgreSQL, con volumen para persistencia.
- Todos los contenedores se comunican a través de una red interna (bridge) y se orquestan con `docker-compose`.

---

## 3. Procedimiento de Despliegue Paso a Paso

### 3.1 Crear instancia EC2 en AWS Learner Lab

1. Región: `us-east-1`
2. Servicio: EC2 → Instancias → Lanzar instancia
3. Nombre: `VZeta-Docker`
4. AMI: `Ubuntu 22.04`
5. Tipo: `t2.micro`
6. Par de claves: `vockey`
7. Grupo de seguridad: puertos **22 (SSH)** y **80 (HTTP)** abiertos
8. Almacenamiento: 20 GB

![Instancia EC2](img/01-instancia-ec2.png)

### 3.2 Conectar por SSH

```bash
ssh -i ~/.ssh/labsuser.pem ubuntu@<IP_PUBLICA>
```

### 3.3 Instalar Docker y Docker Compose

```bash
sudo apt update
sudo apt install -y docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER
newgrp docker
```

Verificar instalación:

```bash
docker --version
docker-compose --version
```

![Docker instalado](img/02-docker-instalado.png)

### 3.4 Clonar repositorio y levantar el stack

```bash
git clone <URL_REPOSITORIO>
cd <nombre_repo>
docker-compose up -d
```

Verificar contenedores:

```bash
docker-compose ps
```

![Imágenes construidas](img/03-imagenes-construidas.png)
![Stack levantado](img/04-stack-up.png)

### 3.5 Comprobar funcionamiento

```bash
curl http://localhost/
```

O desde navegador: `http://<IP_PUBLICA>/`

![Funcionamiento por curl/navegador](img/07-curl-browser.png)

### 3.6 Verificar persistencia (IL 3.3)

1. Visita varias veces la URL, anota el contador.
2. Detén el stack:
   ```bash
   docker-compose down
   ```
3. Vuelve a levantarlo:
   ```bash
   docker-compose up -d
   ```
4. Vuelve a consultar; el contador debe continuar desde el valor anterior.

![Persistencia](img/05-persistencia.png)

### 3.7 Usar docker inspect (IL 3.3)

```bash
docker inspect db_container | grep -A 10 Mounts
```

También inspeccionar la red y el volumen:

```bash
docker inspect app_network
docker volume inspect postgres_data
```

![Inspect Mounts](img/06-inspect-mounts.png)

### 3.8 Operaciones de ciclo de vida (IL 2.3)

| Operación | Comando |
|-----------|---------|
| Logs | `docker logs myapp_container` |
| Stats | `docker stats --no-stream myapp_container db_container nginx` |
| Reinicio | `docker restart mynginx_container` |
| Detención | `docker stop mynginx_container` |
| Arranque | `docker start mynginx_container` |
| Renombrado | `docker rename myapp_container myapp_renamed` |
| Renombrar de vuelta | `docker rename myapp_renamed myapp_container` |
| Eliminar contenedor | `docker rm <contenedor>` (solo si no está en uso) |
| Eliminar imagen | `docker rmi <imagen_id>` (solo si no está en uso) |

Al finalizar, asegurar que el stack esté operativo:

```bash
docker-compose up -d
```

---

## 4. Evidencias Completas

Todas las imágenes se encuentran en la carpeta `img/`:

| Figura | Descripción |
|--------|-------------|
| 1 | Instancia EC2 en AWS |
| 2 | Docker y Docker Compose instalados |
| 3 | Imágenes construidas (`docker images`) |
| 4 | Stack levantado (`docker-compose ps`) |
| 5 | Persistencia del contador de visitas |
| 6 | Salida de `docker inspect` mostrando Mounts |
| 7 | Aplicación funcionando desde navegador/curl |

---

## 5. Conclusiones

Se ha implementado exitosamente un stack de tres servicios (NGINX + Flask + PostgreSQL) usando Docker Compose en una instancia EC2 de AWS. La aplicación Flask registra visitas y las persiste en PostgreSQL gracias al volumen montado. Se realizaron todas las operaciones de verificación, inspección y ciclo de vida exigidas (logs, stats, restart, stop/start, rename, rm). La solución es ligera, portable y cumple con los requisitos de VZeta, demostrando la viabilidad de contenedores sobre hipervisores en este contexto.

---

**Enlace al repositorio:** [https://github.com/lascsentinel/vzeta-docker-deploy](https://github.com/lascsentinel/vzeta-docker-deploy)

---

## 🛡️ Capa de Seguridad y Mantenimiento Automatizado

Este repositorio cuenta con auditoría continua en GitHub Actions (`.github/workflows/security-scan.yml`) usando **únicamente herramientas 100% gratuitas / open-source**:

- **Detección de secretos:** `gitleaks` CLI `v8.30.1` (licencia MIT, sin cuotas ni llaves comerciales).
- **Auditoría de dependencias (CVE):** `google/osv-scanner-action` `v2.7.1` (Apache-2.0) contra la base pública OSV.
- **Análisis estático y pruebas:** `Bandit`, `Ruff` (reglas de seguridad), `ShellCheck` (scripts `.sh`) y `Pytest` (`tests/`).
- **Actualizaciones semanales:** `.github/dependabot.yml` para acciones, contenedores y dependencias.

> **📌 Regla obligatoria de mantenimiento:** Cada vez que se agregue una funcionalidad, portal o mejora de seguridad, se **debe actualizar también este `README.md`** en el mismo cambio o Pull Request.

---

## 🤝 Cómo Contribuir (Humanos e IA)

¡Las mejoras de la comunidad y las propuestas asistidas por **IA** (Claude, Antigravity, Cursor, Copilot, ChatGPT) son bienvenidas mediante **Fork + Pull Request**!

- Lee la guía paso a paso en [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- Nadie modifica la rama principal directamente: envía tu PR desde un Fork y el Owner lo revisará tras pasar los escáneres gratuitos de seguridad.

---

## 📜 Términos de Uso
El uso de este repositorio está sujeto a [`TERMS_OF_USE.md`](./TERMS_OF_USE.md).
