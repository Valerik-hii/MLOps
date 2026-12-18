# ДЗ 11: Kubernetes Config — ConfigMap, Secret, Service

## Что добавлено

В дополнение к базовому Deployment из ДЗ 10 добавлены:

- **ConfigMap** (`serve-config`) — хранит нечувствительную конфигурацию: путь к модели, уровень логирования, название сервиса.
- **Secret** (`serve-secret`) — хранит API-ключ в base64-кодировке. Подключается через `secretKeyRef`.
- **Service** (`serve-service`) — предоставляет стабильный сетевой доступ к подам через NodePort.

## Манифесты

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

### secret.yaml

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: serve-secret
  namespace: mlops
type: Opaque
data:
  API_KEY: <base64 строка>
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

### Обновлённый deployment.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: serve-deployment
  namespace: mlops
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
        env:
        - name: API_KEY
          valueFrom:
            secretKeyRef:
              name: serve-secret
              key: API_KEY
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

## Проверка

# Port-forward
kubectl port-forward pod/serve-deployment-6597c7fdc5-s8d5f -n mlops 8080:8000

# Health check
Invoke-RestMethod -Uri "http://localhost:8080/health"
# {"status":"ok","model":"/app/data/model.onnx"}

# Предсказание
Invoke-RestMethod -Uri "http://localhost:8080/predict" -Method Post -ContentType "application/json" -Body '{"features": [[1.0], [6.0], [8.0]]}'
# predictions: {-3.54, 9.39, 14.57}

## Модель в образе, а не в PVC
В Kind на Windows hostPath-монтирования не работают — контейнер ноды Kind не видит файловую систему хоста напрямую. Поэтому тут модель скопирована в образ через Dockerfile.serve-k8s.