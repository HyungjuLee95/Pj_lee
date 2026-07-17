# Frontend 기존 프로젝트 연결

`code`는 현재 프로젝트에 반영되어 검증된 통합 파일의 스냅샷입니다.

## 연결 순서

1. `monitor.ts`에 신규 View 여섯 개를 추가합니다.
2. `navigation.ts`에 NEW MONITORING 및 INTERFACE 메뉴를 추가합니다.
3. `NewFeatureRouter.tsx`를 날짜 폴더 Root에 둡니다.
4. `PoMonitor.tsx`에서 `newFeatureViews.includes(view)` 분기를 HRD/FeatureView보다 앞에 둡니다.
5. 기본 View를 `system-dashboard`로 지정합니다.
6. `globals.css`의 `NEW_Features_20260716` Block을 추가합니다.

## 신규 View

```text
system-dashboard
namespace-inventory
system-topology
performance-analysis
incident-history
collector-status
```

기존 파일 전체를 덮어쓸 경우 사내 추가 변경이 사라질 수 있으므로 Diff 병합을 권장합니다.

