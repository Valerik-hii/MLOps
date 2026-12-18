# ДЗ 10: Kubernetes — развертывание сервиса инференса

В проекте развёрнут сервис инференса `mlops-serve-k8s` в Kubernetes-кластере,
поднятом локально через Kind (Kubernetes in Docker).

Компоненты:

| Ресурс | Имя | Назначение |
| --- | --- | --- |
| Namespace | `mlops` | Логическое разделение ресурсов |
| ConfigMap | `serve-config` | Конфигурация (MODEL_PATH, LOG_LEVEL) |
| Deployment | `serve-deployment` | 3 реплики пода с сервисом |
| Service | `serve-service` | NodePort-доступ к подам |

## Манифесты

### namespace.yaml

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: mlops
  labels:
    name: mlops
```
### configmap.yaml

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: serve-config
  namespace: mlops
data:
  MODEL_PATH: "/app/data/model.onnx"
  LOG_LEVEL: "info"
  SERVICE_NAME: "chemistry-mass-regression"
```
### deployment.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: serve-deployment
  namespace: mlops
  labels:
    app: serve
spec:
  replicas: 3
  selector:
    matchLabels:
      app: serve
  template:
    metadata:
      labels:
        app: serve
    spec:
      containers:
      - name: serve
        image: mlops-serve-k8s:1.0
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: serve-config
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

### service.yaml

```yaml
apiVersion: v1
kind: Service
metadata:
  name: serve-service
  namespace: mlops
spec:
  selector:
    app: serve
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: NodePort
```

# Развертывание
1. Создание кластера Kind
```bash
kind create cluster --name mlops-cluster
```

2. Сборка и загрузка образа
Модель model.onnx копируется внутрь образа через Dockerfile.serve-k8s, поскольку на Windows с Kind не работают hostPath-монтирования из хоста.
```bash
docker build -f docker/Dockerfile.serve-k8s -t mlops-serve-k8s:1.0 .
kind load docker-image mlops-serve-k8s:1.0 --name mlops-cluster
```

3. Применение манифестов
```bash
kubectl apply -f namespace.yaml
kubectl apply -f configmap.yaml
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
```

4. Проверка подов
```bash
kubectl get pods -n mlops
```
# NAME                                READY   STATUS    RESTARTS   AGE
# serve-deployment-5c9dccfd8-5wz99    1/1     Running   0          2m
# serve-deployment-5c9dccfd8-r5dkt    1/1     Running   0          2m
# serve-deployment-5c9dccfd8-zb7tg    1/1     Running   0          2m

# Доступ к сервису
NodePort в Kind не пробрасывается на localhost Windows без дополнительной настройк (extraPortMappings в конфиге кластера). Поэтому используется kubectl port-forward:
```bash
kubectl port-forward pod/serve-deployment-5c9dccfd8-5wz99 -n mlops 8080:8000
Health check
```

```powershell
Invoke-RestMethod -Uri "http://localhost:8080/health"
```

# status    model
# ------    -----
# ok        /app/data/model.onnx

Предсказание
```powershell
Invoke-RestMethod -Uri "http://localhost:8080/predict" -Method Post -ContentType "application/json" -Body '{"features": [[1.0], [6.0], [8.0]]}'
```
# predictions: {-3.54, 9.39, 14.57}

# Модель в образе, а не в томе
На локальном Windows с Kind hostPath-монтирования не работают: контейнер ноды Kind не видит файловую систему хоста напрямую. Поэтому тут модель скопирована в образ через Dockerfile.serve-k8s.

# Масштабирование
```bash
kubectl scale deployment serve-deployment -n mlops --replicas=5
```

# Очистка
```bash
kubectl delete namespace mlops
kind delete cluster --name mlops-cluster
```