# 🐼 Pink Panda Budget V2

## 1. 프로젝트 소개

Pink Panda Budget V2는 Python으로 개발한
파일 입출력 기반의 콘솔 가계부 프로그램 입니다.

수입과 지출을 기록하고 검색하며 월별 소비 내역,
예산 사용률 및 카테고리를 관리할 수 있습니다.

데이터 보호와 유지보수 가능한 구조를 목표로
개발하였습니다.

## 2. 개발 환경

- Python 3.10 이상
- Windows 
- VS Code
- PowerShell
- Git
- python 표준 라이브러리 사용
- 외부 패키지 설치 불필요

## 3. 실행 방법

프로젝트 최상위 폴더에서 실행합니다.

```powershell\
python -m budget_qpp -help
```

명령어별 도움말:

python -m budget_app add -help
python -m budget_app list -help
```

## 4. 핵심 기능

| 명령어 | 기능 |
|---|---|
| add | 수입 및 지출 등록 |
| list | 최근 거래 목록 조회 |
| search | 조건별 거래 검색 |
| summary | 월별 수입, 지출, 잔액 요약 |
| budget | 월별 예산 설정 및 조회 |
| category | 카테고리 등록, 조회, 삭제 |
| update | 기존 거래 수정 |
| delete | 거래 삭제 및 삭제 확인 |
| import | CSV 거래 데이터 가져오기 |
| export | CSV 거래 데이터 내보내기 |

## 5. 명령어 사용 예시

### 거래 등록

```powershell
python -m budget_app add
```

날짜, 거래 유형, 카테고리, 금액,
메모, 태그를 순서대로 입력합니다.

### 거래 목록

```powershell
python -m budget_app list -limit 10
```

### 거래 검색

```powershell
python -m budget_app search -category coffee
python -m budget_app search -type expense
python -m budget_app search -keyword Coffee
python -m budget_app search -tag cafe
python -m budget_app search -start 2026-12-01 -end 2026-12-31
```

### 월별 요약

```powershell
python -m budget_app summary -month 2026-12 -top 5
```

### 예산 관리

```powershell
python -m budget_app budget set -month 2026-12 -amount 500000
python -m budget_app budget get -month 2026-12
```

예산을 초과하면 경고 메시지가 출력됩니다.

### 카테고리 관리

```powershell
python -m budget_app category list
python -m budget_app category add -name banana
python -m budget_app category remove -name banana
```

사용 중인 카테고리는 삭제할 수 없습니다.

### 거래 수정

```powershell
python -m budget_app update -id "실제거래ID" -amount 5500
```

### 거래 삭제

```powershell
python -m budget_app delete -id "실제거래ID"
```

삭제 확인 질문에 y를 입력해야 삭제됩니다.

### CSV 가져오기

```powershell
python -m budget_app import -file sample.csv
```

### CSV 내보내기

```powershell
python -m budget_app export -file december.csv -month 2026-12
```

기간별 내보내기:

```powershell
python -m budget_app export -file period.csv -start 2026-12-01 -end 2026-12-31
```

기존 내보내기 파일은 덮어쓰지 않습니다.

## 6. 프로젝트 구조

```text
pink-panda-budget-v2/
├── budget_app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── models.py
│   ├── repository.py
│   ├── service.py
│   ├── cli.py
│   └── decorators.py
├── data/
├── tests/
├── .gitignore
└── README.md
```

## 7. 데이터 저장 구조

기본 데이터 저장 위치는 data 폴더입니다.

- transactions.csv: 거래 내역
- categories.csv: 카테고리
- budgets.csv: 월별 예산

데이터 파일은 필요한 시점에 자동 생성됩니다.

다른 데이터 폴더 사용:

```powershell
python -m budget_app -data-dir test-data list
```

### 거래 저장 CSV 구조

```csv
id,type,date,amount,category,memo,tags
```

### 가져오기 및 내보내기 CSV 구조

```csv
date,type,category,amount,memo,tags
2026-12-01,income,allowance,50000,Allowance,
2026-12-02,expense,coffee,4500,Coffee,"coffee,cafe"
2026-12-03,expense,food,3000,Banana,fruit
```

필수 항목은 date, type, category, amount입니다.

CSV 가져오기는 UTF-8 및 UTF-8 BOM을 지원합니다.
내보내기는 UTF-8 BOM 형식으로 저장합니다.

## 8. 주요 기술

- Dataclass 기반 거래 데이터 모델
- 클래스 및 객체 지향 설계
- 모듈별 역할 분리
- 타입 힌트
- Generator 및 yield 기반 파일 읽기
- heapq 기반 최근 거래 선택
- Decorator 기반 공통 오류 처리
- argparse 기반 CLI 명령어 처리
- UUID 기반 고유 거래 ID
- CSV 파일 입출력
- 임시 파일을 이용한 안전한 파일 교체

## 9. 데이터 보호

- 잘못된 날짜 및 금액 입력 차단
- 중복 거래 ID 차단
- 존재하지 않는 카테고리 사용 차단
- 사용 중인 카테고리 삭제 차단
- 거래 삭제 전 사용자 확인
- 거래 수정 및 삭제 시 임시 파일 사용
- 기존 CSV 내보내기 파일 보호
- .gitignore를 통한 개인 데이터 제외

## 10. 통합 검사 결과

- 핵심 CLI 기능 10개 검사 통과
- 명령어 도움말 검사 통과
- 예산 초과 경고 검사 통과
- 거래 삭제 취소 검사 통과
- 잘못된 입력 차단 검사 통과
- 기존 내보내기 파일 보호 검사 통과
- 기존 실제 데이터 보존 확인
- 임시 검사 폴더 자동 정리 확인

최종 검사 결과:

```text
CLI INTEGRATION SAFETY CHECK: PASS
PYTHON EXIT CODE: 0
```

## 11. 제한 사항

- 동일 CSV를 반복 가져오면 거래가 중복될 수 있습니다.
- 일부 CSV 행의 가져오기가 실패해도 성공한 행은 유지됩니다.
- 동시 실행 및 대용량 성능은 별도로 검증하지 않았습니다.

## 12. 학습 목표

Python 파일 입출력, 객체 지향 프로그래밍,
예외 처리, 제너레이터, 데코레이터, 타입 힌트,
CLI 설계 및 데이터 보호 기술을 학습하였습니다.

## 13. 개발자

- Developer: 배진순
- Project: Pink Panda Budget V2
- Version: 2.0
- Created: 2026

🐼 Pink Panda Budget V2