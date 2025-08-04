# 안전 계획서 (Safety Plan)

## 문서 이력
| 날짜         | 버전  | 작성자      | 설명                   |
| ------------ | ------ | ------------ | ------------------------ |
| 2025.07.21   | 1.0    | 김석현 | 최초 작성 |

---

## 목차
1. 문서 이력
2. 소개
  - Safety Plan의 목적
  - 기능 안전 구현 범위
  - 산출물 목록
3. Item 정의
4. 목표 및 활동
  - 목표
  - 활동 및 책임
5. 안전 문화
6. Safety Lifecycle
7. 역할
8. Confirmation Measures

---

## 소개
**Safety Plan은 ISO26262 - Part2 6.4절에서 권고하는 "안전활동계획 작성"에 따라작성한다.**
**권고에 따라 목표, 활동과 책임, 지속기간 및 산출물 등을 포함하여 작성한다.**

### Safety Plan의 목적
본 계획은 자율주행 주차 로봇 시스템 프로젝트에서 ISO 26262 기반 기능 안전 절차를 실습 수준으로 적용하여, 사고 시나리오 분석, 안전 목표 수립, 구현 및 검증 활동을 체계적으로 수행하고자 하는 목적을 가진다.

### 기능 안전 구현 범위
- 적용:
    - Concept phase
    - Product Development at the System Level
    - Product Development at the Software Level
- 비적용:
    - Product Development at the Hardware Level
    - Production and Operation

### 산출물 목록
- Safety Plan(기능 안전 계획서)
- HARA(Hazard Analysis and Risk Assessment)
- FSC(Functional Safety Concept)
- TSC(Technical Safety Concept) - Including TSR
- Software Safety Requirements 와 아키텍처 문서
- 테스트 로그 및 검토 체크리스트
- Safety Case 발표 자료

---

## Item 정의
**Item 정의는 ISO2626 - Part3 5.4에서의 Item 정의 작성 권고를 따른다**   
*자세한 내용은 별도의 'item_definition.md'에서 정의한다.   
본 프로젝트에서 정의된 아이템은 '자율주행 주차 로봇 시스템'으로, 운전자가 건물 입구의 팔레트에 차량을 정차하면, 로봇이 이를 들어올려 주차 공간으로 자율 주행하여 보관한다. 시스템은 다음의 주요 서브시스템으로 구성된다:

- ROS 2 기반 주행 제어
- SLAM 기반 자율주행 기능 (LiDAR, IMU, 엔코더 포함)
- 리프트 구동부

---

## 목표 및 활동

### 목표
자율주행 및 리프트 제어 과정에서 발생할 수 있는 기능적 위험을 정의하고, ISO 26262 원칙에 따라 이를 감소 또는 제거하며, 그 근거를 문서화한다.

### 활동 및 책임
| 활동                            | 책임자           | 일정                  |
| ----------------------------- | ---------------- | --------------------- |
| 안전 계획 수립                   | 김석현 (FSM)      | 3주차                  |
| Item 정의                      | 김석현            | 3주차                   |
| HARA 수행 및 ASIL 평가           | 백민재, 이승원     | 3주차             |
| Safety Goal 및 FSR 도출         | 김석현            | 4주차             |
| TSR 정의 및 아키텍처 설계         | 이승원, 김석현     | 4주차             |
| 구현 및 테스트 수행              | 김재희, 김서현     | 5-6주차           |
| Safety Case 작성                | 김재희            | 7주차                |

---

## 안전 문화
- 기능 안전은 프로젝트의 핵심 학습 목표 중 하나로 설정함
- 개발 일정이나 구현 효율보다 **위험 요소 식별과 대응**을 우선 고려함
- 각자의 역할과 결정 내용은 문서화하여 **책임과 변경 내역을 명확히 관리**
- **동료 간 검토**와 피드백을 장려하며, 실수나 문제 발생 시 자유롭게 공유하고 함께 해결함
- 문서, 코드, 테스트 기록 등을 팀원이 **일관된 기준에 따라 작성·관리**하도록 협의함
- ISO 26262 적용은 실제 개발과 병행되며, 과정 자체를 기능 안전 학습 기회로 삼음

---

## Safety Lifecycle
**본 프로젝트의 Safety Lifecycle(안전 생애주기)은 다음을 따른다.**   
1. Concept phase
2. Product Development at the System Level
3. Product Development at the Software Level

**아래의 과정들은 프로젝트 특성상 제외한다.**   
- Product Development at the Hardware Level
- Production and Operation

---

## 역할
| 역할                       | 담당자         |
| -------------------------- | -------------- |
| FSM (기능 안전 관리자)       | 김석현          |
| HARA 분석자                 | 백민재          |
| ASIL 평가자                 | 이승원          |
| 요구사항 문서 관리자         | 김석현          |
| 검토자 (리뷰어)             | 김서현          |
| Safety Case 작성자         | 김재희          |

---

## Confirmation Measures
- **기능 안전 감사**: 실습 기간 동안 1회 내부 점검 수행 예정
- **기능 안전 평가**: 최종 Safety Case 발표를 통해 전체 활동 검토 및 평가
