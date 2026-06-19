# Deployment Guide

## Prerequisites

Make sure Docker Desktop is running with Kubernetes enabled.

## Step 1: Deploy PostgreSQL

```bash
kubectl apply -f k8s/postgres-pvc.yaml
kubectl apply -f k8s/postgres-deployment.yaml
```

Wait ~30 seconds, then verify:

```bash
kubectl get pods -l app=postgres
# Expected: postgres-db-xxx   1/1   Running
```

## Step 2: Deploy the Flask App

```bash
kubectl apply -f k8s/app-deployment.yaml
```

Wait ~20 seconds, then verify:

```bash
kubectl get pods -l app=employee-app
# Expected: employee-app-deployment-xxx   1/1   Running (x2)

kubectl get svc employee-app-service
# Expected: employee-app-service   NodePort   32050:5000
```

## Step 3: Access the Application

Open http://localhost:32050 in a browser.

- **Login credentials:** admin / admin123
- **Health check:** http://localhost:32050/health

## Useful Commands

| Command | Purpose |
|---------|---------|
| `kubectl get all` | List all resources in namespace |
| `kubectl get pods -w` | Watch pod status in real-time |
| `kubectl logs -l app=employee-app` | View Flask application logs |
| `kubectl logs -l app=postgres` | View PostgreSQL logs |
| `kubectl describe pod <pod-name>` | Debug a failing pod |
| `kubectl delete -f k8s/` | Tear down the entire stack |
| `kubectl rollout restart deployment/employee-app-deployment` | Rolling restart of app pods |

## Troubleshooting

**PostgreSQL not starting:**
```bash
kubectl describe pod -l app=postgres
kubectl logs -l app=postgres
```

**App not connecting to DB:**
```bash
kubectl logs -l app=employee-app
# Look for "DB init attempt" messages
```

**Can't reach localhost:32050:**
```bash
kubectl get svc employee-app-service
# Ensure nodePort shows 32050
```

## Tear Down

```bash
kubectl delete -f k8s/
```
