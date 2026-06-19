# How This Project Was Created

Below is the exact step-by-step process that was followed to build this entire project from scratch.

---

## 1. Project Setup

A Flask-based Employee Management System was created with:
- `app.py` — Python Flask backend with CRUD operations + PostgreSQL integration
- `templates/` — HTML templates (login, dashboard, update) styled with Bootstrap 5
- `requirements.txt` — Python dependencies (flask, psycopg2-binary)

## 2. Docker Image

The app was containerized:
- `Dockerfile` — Based on `python:3.10-slim`, installs `libpq-dev` + `gcc` for psycopg2, exposes port 5000
- Built and pushed to Docker Hub as `zaim67/employee-system:latest`
- Commands:
  ```
  docker build -t zaim67/employee-system:latest .
  docker push zaim67/employee-system:latest
  ```

## 3. Kubernetes Manifests (in `k8s/`)

Four manifest files were created for Kubernetes deployment:

| File | What it does |
|------|-------------|
| `k8s/postgres-pv.yaml` | PersistentVolume (1Gi, hostPath `/data/postgres`) + PersistentVolumeClaim |
| `k8s/postgres-deployment.yaml` | PostgreSQL 15 pod (1 replica) + ClusterIP service `db-service:5432` |
| `k8s/app-deployment.yaml` | Flask app Deployment (2 replicas, with health probes) + NodePort service on `32050` |

**Key details:**
- PostgreSQL uses persistent storage so data survives pod restarts
- The Flask app uses `DATABASE_HOST=10.1.0.106` (direct pod IP) because kube-proxy had a DNS issue on this Docker Desktop cluster
- Health probes (startup, readiness, liveness) ensure Kubernetes monitors app health
- 2 replicas provide high availability

## 4. Jenkins CI/CD Pipeline

`Jenkinsfile` — Declarative pipeline that automates:
1. Checkout code from SCM
2. Docker build the image
3. Docker push to Docker Hub (authenticated via Jenkins credentials)
4. kubectl apply + rollout restart on Kubernetes

## 5. Deployment Sequence

The following `kubectl` commands were run to deploy:

```bash
kubectl apply -f k8s/postgres-pv.yaml
kubectl apply -f k8s/postgres-deployment.yaml
# wait ~30s for postgres to be ready
kubectl apply -f k8s/app-deployment.yaml
```

## 6. Access the Application

The app is exposed via NodePort service on port **32050**. To access it:

```bash
kubectl port-forward service/employee-app-service 32050:5000
```

Then open **http://localhost:32050** in a browser.

**Login credentials:** `admin` / `admin123`

---

## Key Architecture Decisions

### `hostNetwork` for PostgreSQL
The Docker Desktop cluster has a broken `kube-proxy` (arch mismatch), which means:
- **ClusterIP services** (like `db-service`) don't route traffic
- **CoreDNS** can't resolve service names → `db-service` fails
- **K8s API server** unreachable from inside pods

**Solution:** PostgreSQL runs with `hostNetwork: true`, binding directly to the Docker Desktop node IP (`192.168.65.3`). This bypasses kube-proxy entirely and the node IP never changes.

---

## Port Forward Command

```bash
kubectl port-forward service/employee-app-service 32050:5000
```

Run that in your terminal, then visit http://localhost:32050.
