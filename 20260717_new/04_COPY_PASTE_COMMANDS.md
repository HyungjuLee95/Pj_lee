# 내부망 복사 명령

아래 명령은 기능 코드를 날짜별 목적지에 배치합니다. `_integration/current_project_files`는 자동 덮어쓰기하지 않습니다.

```powershell
$pkg = 'D:\transfer\20260717_new'
$project = 'D:\company\hynix-po-monitor'
```

## 1. 목적지 생성

```powershell
$backendFeature = "$project\backend\app\NEW_Features_20260716"
$backendIntegration = "$project\backend\app\new_integrations_20260716"
$backendShared = "$project\backend\app\shared_20260716"
$frontendFeature = "$project\frontend\src\NEW_Features_20260716"

New-Item -ItemType Directory -Force -Path $backendFeature,$backendIntegration,$backendShared,"$frontendFeature\pages","$frontendFeature\components" | Out-Null
```

## 2. Backend 공통

```powershell
Copy-Item "$pkg\backend\_shared\code\database.py" "$backendShared\database.py"
Copy-Item "$pkg\backend\_shared\code\response.py" "$backendShared\response.py"
Copy-Item "$pkg\backend\_shared\code\scheduler_lock.py" "$backendShared\scheduler_lock.py"
Copy-Item "$pkg\backend\_shared\code\__init__.py" "$backendShared\__init__.py"
Copy-Item "$pkg\backend\_shared\code\repository.py" "$backendFeature\repository.py"
```

## 3. Backend 기준정보·I/F

```powershell
Copy-Item "$pkg\backend\01_system_registry\code" "$backendFeature\system_registry" -Recurse

Copy-Item "$pkg\backend\02_namespace_parser\code\namespace_parser.py" "$backendFeature\namespace_parser.py"
New-Item -ItemType Directory -Force -Path "$backendFeature\namespace_inventory" | Out-Null
Copy-Item "$pkg\backend\02_namespace_parser\code\router.py" "$backendFeature\namespace_inventory\router.py"
Copy-Item "$pkg\backend\02_namespace_parser\code\__init__.py" "$backendFeature\namespace_inventory\__init__.py"

Copy-Item "$pkg\backend\03_interface_inventory\code" "$backendFeature\interface_inventory" -Recurse
Copy-Item "$pkg\backend\04_system_topology\code" "$backendFeature\system_topology" -Recurse
```

목적지 폴더가 이미 있으면 `Copy-Item code folder`가 중첩될 수 있으므로, 기존 날짜 폴더가 있는 프로젝트에서는 파일 단위 Diff 병합을 사용합니다.

## 4. 외부 연동과 Collector

```powershell
Copy-Item "$pkg\backend\_external_integrations\code\*" $backendIntegration
Copy-Item "$pkg\backend\05_message_collector\code" "$backendFeature\message_collector" -Recurse
```

WSDL/Benchmark Script:

```powershell
New-Item -ItemType Directory -Force -Path "$project\backend\scripts" | Out-Null
Copy-Item "$pkg\backend\_external_integrations\scripts\*" "$project\backend\scripts"
```

## 5. Backend 집계·이력·채널

```powershell
Copy-Item "$pkg\backend\06_monitoring_dashboard\code" "$backendFeature\monitoring_dashboard" -Recurse
Copy-Item "$pkg\backend\07_performance_analysis\code" "$backendFeature\performance_analysis" -Recurse
Copy-Item "$pkg\backend\08_incident_history\code" "$backendFeature\incident_history" -Recurse

New-Item -ItemType Directory -Force -Path "$backendFeature\error_analysis" | Out-Null
Copy-Item "$pkg\backend\09_error_analysis\code\router.py" "$backendFeature\error_analysis\router.py"
Copy-Item "$pkg\backend\09_error_analysis\code\__init__.py" "$backendFeature\error_analysis\__init__.py"
Copy-Item "$pkg\backend\09_error_analysis\code\error_signature.py" "$backendFeature\error_signature.py"

New-Item -ItemType Directory -Force -Path "$backendFeature\channel_operations" | Out-Null
Copy-Item "$pkg\backend\10_channel_operations\code\router.py" "$backendFeature\channel_operations\router.py"
Copy-Item "$pkg\backend\10_channel_operations\code\__init__.py" "$backendFeature\channel_operations\__init__.py"
```

`10_channel_operations/code/existing`은 비교용이며 기존 `routers/sap_po.py`, `sap_cc_service.py`, `channel.py`를 무조건 덮어쓰지 않습니다.

## 6. Backend 집합 Router와 Bootstrap

```powershell
Copy-Item "$pkg\backend\_integration\code\router.py" "$backendFeature\router.py"
Copy-Item "$pkg\backend\_integration\code\bootstrap.py" "$backendFeature\bootstrap.py"
```

그 후 `_integration/README.md`를 보고 `main.py`, `config.py`, `scheduler.py`, `.env`를 Diff 병합합니다.

## 7. Backend Test

```powershell
Copy-Item "$pkg\backend\_tests\test_new_features_20260716.py" "$project\backend\tests\test_new_features_20260716.py"
cd "$project\backend"
python -m pytest -q
```

## 8. Frontend 공통과 Page

```powershell
Copy-Item "$pkg\frontend\_shared\code\api.ts" "$frontendFeature\api.ts"
Copy-Item "$pkg\frontend\_shared\code\types.ts" "$frontendFeature\types.ts"
Copy-Item "$pkg\frontend\_shared\code\demo.ts" "$frontendFeature\demo.ts"
Copy-Item "$pkg\frontend\_shared\code\components\FeatureHeader.tsx" "$frontendFeature\components\FeatureHeader.tsx"

Copy-Item "$pkg\frontend\01_monitoring_dashboard\code\OperationsDashboardPage.tsx" "$frontendFeature\pages\OperationsDashboardPage.tsx"
Copy-Item "$pkg\frontend\02_namespace_interface_inventory\code\NamespaceInventoryPage.tsx" "$frontendFeature\pages\NamespaceInventoryPage.tsx"
Copy-Item "$pkg\frontend\03_system_topology\code\SystemTopologyPage.tsx" "$frontendFeature\pages\SystemTopologyPage.tsx"
Copy-Item "$pkg\frontend\04_performance_analysis\code\PerformanceAnalysisPage.tsx" "$frontendFeature\pages\PerformanceAnalysisPage.tsx"
Copy-Item "$pkg\frontend\05_incident_error_history\code\IncidentHistoryPage.tsx" "$frontendFeature\pages\IncidentHistoryPage.tsx"
Copy-Item "$pkg\frontend\06_collector_status\code\CollectorStatusPage.tsx" "$frontendFeature\pages\CollectorStatusPage.tsx"
Copy-Item "$pkg\frontend\_integration\code\NewFeatureRouter.tsx" "$frontendFeature\NewFeatureRouter.tsx"
```

## 9. Frontend 기존 파일 병합

다음은 사내 변경을 보존하기 위해 자동 복사하지 않습니다.

```text
frontend/_integration/code/navigation.ts
frontend/_integration/code/monitor.ts
frontend/_integration/code/PoMonitor.tsx
frontend/_integration/code/globals.css
```

Diff Tool로 기존 목적지에 병합한 뒤:

```powershell
cd $project
npm run lint
npm test
npm run build
```
