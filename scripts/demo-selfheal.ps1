$ErrorActionPreference = 'Stop'
$ns = 'task-manager'
kubectl --context minikube get pods -n $ns -l app=tasks-service
$pod = kubectl --context minikube get pods -n $ns -l app=tasks-service -o 'jsonpath={.items[0].metadata.name}'
if ($LASTEXITCODE -ne 0 -or -not $pod) { throw 'Pod not found' }
kubectl --context minikube delete pod $pod -n $ns
if ($LASTEXITCODE -ne 0) { throw 'Delete failed' }
kubectl --context minikube get pods -n $ns -l app=tasks-service -w
