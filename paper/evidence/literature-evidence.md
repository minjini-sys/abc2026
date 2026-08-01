# Literature Evidence — AI 퀀트 메이커

작성 스킬: `.claude/skills/ai-quant-paper/research-evidence`
조사 방법: WebSearch/WebFetch로 실제 문헌을 검색·확인 (저자·연도·출처를 검색 결과에서 그대로 옮김)
확인 날짜: **2026-08-01**

각 문헌은 저자·연도·출처를 실제 검색 결과에서 확인한 것만 기록했다. 하나라도 확인이 안 된 필드는 `[출처 확인 필요]`로 남겨두고 지어내지 않았다.

---

### [Human-Centered AI] Human-Centered Artificial Intelligence: Reliable, Safe & Trustworthy
- 저자: Ben Shneiderman
- 연도: 2020
- 출처: International Journal of Human-Computer Interaction, 36(6), 495-504 (arXiv:2002.04087에 사전인쇄본도 있음)
- 핵심 내용: 인간의 통제 수준과 컴퓨터 자동화 수준을 별개 축으로 두고, 두 수준을 동시에 높여야 신뢰할 수 있고 안전하며 믿을 수 있는(Reliable, Safe & Trustworthy) AI 시스템이 된다는 프레임워크를 제시.
- 본 연구와의 관련성: 본 시스템이 LLM(높은 자동화)이 가설을 생성하되 화이트리스트 검증 게이트와 사용자 최종 선택(높은 인간 통제)을 함께 두는 설계를, "자동화와 인간 통제를 동시에 높인다"는 HCAI 프레임워크로 정당화할 수 있음(RQ2와 연결).
- 본문 인용 예정 위치: 관련 연구 절, 제안 시스템의 검증 게이트 논거
- 검증: arXiv 페이지에서 저자·제출일 직접 확인. 학술지 권/호/쪽수는 검색 결과 스니펫 기준(원문 학술지 페이지 직접 접속은 못 함) — 학술지 서지사항은 인용 전 한 번 더 대조 권장.

### [Explainable AI × Accessibility] A Survey of Accessible Explainable Artificial Intelligence Research
- 저자: Chukwunonso Henry Nwokoye, Maria J. P. Peixoto, Akriti Pandey, Lauren Pardy, Mahadeo Sukhai, Peter R. Lewis
- 연도: 2025 발행(early access)/2026 정식 권호 배정 — 아래 검증 참고
- 출처: IEEE Transactions on Technology and Society, DOI 10.1109/TTS.2025.3636017. 확인된 두 가지 서지 형태가 있음: (a) 저자 소속 연구실 페이지(trustworthyai.ca, 2025-12 기준) 표기 "early access, pp. 1-10, 2025", (b) 별도 검색 결과 표기 "vol. 7, no. 1, pp. 60-69, 2026". 같은 DOI를 가리키므로 동일 논문이 early access에서 정식 호(7권 1호)로 이관된 것으로 추정되나, 두 출처가 상이해 **[재조사 결과 일부 확정, 최종본 제출 전 IEEE Xplore 원문 재대조 권고]**
- 핵심 내용: 설명가능 AI(XAI) 연구가 장애·비전문가 등 다양한 사용자의 접근성까지 고려했는지를 체계적으로 조사한 서베이.
- 본 연구와의 관련성: "결과 설명을 초보자가 이해할 수 있는 언어로 변환한다"는 본 시스템의 목표(`core/explain.py`)를 접근 가능한 XAI 연구 흐름과 연결. 다만 본 시스템은 사용성 검증을 하지 않았으므로, 이 문헌은 "설계 목표의 이론적 근거"로만 인용하고 "본 시스템이 접근 가능한 XAI를 달성했다"는 결론으로 확대하지 않는다.
- 본문 인용 예정 위치: 관련 연구 절, 논의(향후 검증 과제)
- 검증: arXiv abstract 페이지, IEEE Xplore 검색결과, 저자 소속 연구실(trustworthyai.ca) 3개 출처에서 저자 전원 확인. 권/호/쪽수는 출처 간 상이(early access vs 정식 호) — 완전 해결 아님.

### [Explainable AI × Finance] On the Explainability of Financial Robo-Advice Systems
- 저자: Giulia Vilone, Francesco Sovrano, Michael Lognoul
- 연도: 2024
- 출처: Explainable Artificial Intelligence — Second World Conference, xAI 2024 (Valletta, Malta, 2024-07-17~19), Springer Communications in Computer and Information Science, Vol. 2156, pp. 219-242
- 핵심 내용: 로보어드바이저형 금융 AI 시스템의 설명이 MiFID II 등 EU 금융 규제의 설명 요구사항을 충족하는지 실제 사례로 분석.
- 본 연구와의 관련성: 금융 AI의 설명 책임이 일반 도메인보다 엄격하다는 점을 보여주며, 본 시스템의 면책 문구·리스크 시나리오 제시(`ui/components.py`의 `disclaimer`, `core/explain.py`)가 왜 필요한지의 배경 논거로 사용 가능. 단, 본 시스템이 MiFID 같은 규제 준수를 검증받은 것은 아니므로 규제 준수 주장은 하지 않는다.
- 본문 인용 예정 위치: 관련 연구 절, 논의(규제·신뢰 관점의 한계)
- 검증: 학술대회명·개최지·개최년도·권·쪽수를 University of Namur 연구포털 및 Springer 목차 검색 결과에서 확인.

### [LLM Guardrails] Safeguarding Large Language Models: A Survey
- 저자: Yi Dong, Ronghui Mu, Yanghao Zhang, Siqi Sun, Tianle Zhang, Changshun Wu, Gaojie Jin, Yi Qi, Jinwei Hu, Jie Meng, Saddek Bensalem, Xiaowei Huang
- 연도: 2024
- 출처: arXiv:2406.02622 (cs.CR)
- 핵심 내용: LLM 출력에 대한 가드레일(할루시네이션·공정성·프라이버시·강건성 등 카테고리별 제약)의 최신 동향을 정리한 서베이.
- 본 연구와의 관련성: 본 시스템의 팩터 화이트리스트 + 스키마 검증(`core/schema.py`)을 "출력 후 검증(post-hoc validation) 기반 가드레일"의 구체 사례로 위치시킬 수 있음(RQ2 직접 근거).
- 본문 인용 예정 위치: 관련 연구 절, 검증 게이트 설계 논거
- 검증: arXiv abstract 페이지에서 저자 12인 전원과 제출일 확인.

### [자연어 인터페이스] Natural Language Interfaces for Databases: What Changes for SQL-Literate Users?
- 저자: Panos Ipeirotis, Haotian Zheng
- 연도: 2025 (arXiv:2511.14718)
- 출처: arXiv:2511.14718
- 핵심 내용: 최신 LLM 기반 NL2SQL이 벤치마크 정확도는 높지만(Spider 벤치마크 약 90%), 실제 사용자 연구에서는 SQL에 능숙한 사용자에게 완료 시간·정확도 면에서 유의미한 이점을 주지 못했다는 결과.
- 본 연구와의 관련성: 자연어 인터페이스의 효용이 "전문가 대비 이점"이 아니라 "비전문가의 진입장벽 해소"에 있다는 논지를 뒷받침 — 본 연구가 퀀트 지식이 없는 초보자를 대상으로 자연어 인터뷰의 가치를 주장하는 근거로 적합(RQ1). 반대로 "자연어 인터페이스가 전문가에게도 우월하다"는 과도한 일반화를 경계하는 근거로도 사용 가능.
- 본문 인용 예정 위치: 관련 연구 절, 서론 문제 정의
- 검증: arXiv PDF 메타데이터에서 저자·제목·arXiv ID 직접 확인.

### [퀀트 백테스트 방법론] The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality
- 저자: David H. Bailey, Marcos López de Prado
- 연도: 2014
- 출처: The Journal of Portfolio Management, 40(5), 94-107 (40주년 특별호)
- 핵심 내용: 여러 전략·변형을 시도하고 가장 좋은 것을 고르는 과정(선택 편향)이 백테스트 성과(샤프비율 등)를 과대평가시킨다는 것을 통계적으로 보이고, 이를 보정하는 Deflated Sharpe Ratio를 제안.
- 본 연구와의 관련성: 본 시스템이 하나의 합성 데이터셋에서 3개 가설을 실행한 백테스트 결과를 "검증된 성과"로 과장하지 않아야 하는 방법론적 근거. 논의/한계 절에서 본 시스템의 백테스트가 선택 편향·오버피팅 보정을 수행하지 않는다는 점을 명시하는 데 사용.
- 본문 인용 예정 위치: 제안 시스템(백테스트 엔진) 절의 한계 언급, 논의 및 한계 절
- 검증: JPM 공식 초록 페이지(jpm.pm-research.com) 및 저자 개인 페이지(davidhbailey.com)에서 권/호/쪽수 확인.

### [알고리즘 트레이딩] Application of Machine Learning in Algorithmic Investment Strategies on Global Stock Markets
- 저자: Jan Grudniewicz, Robert Ślepaczuk
- 연도: 2023
- 출처: Research in International Business and Finance, 66(C), DOI 10.1016/j.ribaf.2023.102052
- 핵심 내용: 여러 글로벌 주가지수에 대해 다양한 머신러닝 모델(신경망, KNN, 랜덤포레스트 등)로 생성한 매매신호 기반 알고리즘 투자전략의 위험조정수익률을 비교.
- 본 연구와의 관련성: 학습된 모델이 아닌 규칙 기반 팩터 조합을 쓰는 본 시스템의 백테스트 엔진(`core/backtest.py`)과 대비되는 접근(모델 기반 vs 규칙/팩터 기반)을 관련 연구에서 언급할 때 사용.
- 본문 인용 예정 위치: 관련 연구 절
- 검증: 저자·연도는 최초 검색 결과 및 ResearchGate 게시물에서 확인. 학술지명·권/호·DOI는 IDEAS/RePEc(ideas.repec.org) 서지 데이터베이스에서 재조사로 확인 — **[재조사로 해결됨, 2026-08-01]**.

### [노코드 플랫폼] Establishing a Low-Code/No-Code-Enabled Citizen Development Strategy
- 저자: Björn Binzer, Edona Elshan, Daniel Fürstenau, Till J. Winkler
- 연도: 2024
- 출처: MIS Quarterly Executive, 23(3), 253-273
- 핵심 내용: 24개 기업의 로우코드/노코드 도입 사례를 바탕으로, 비전문 개발자(citizen developer)가 노코드 플랫폼을 조직 내에서 활용하기 위한 전략 프레임워크를 제시.
- 본 연구와의 관련성: 노코드 플랫폼이 "코딩 장벽"은 낮추지만 여전히 "도구를 다루는 역량"과 "요구되는 개념 이해"를 전제한다는 논의(citizen developer의 역량·거버넌스 필요성)를 인용해, 인텔리퀀트·젠포트 같은 노코드 퀀트 플랫폼이 코딩 장벽은 낮췄지만 개념 장벽은 남아있다는 본 연구의 문제 제기를 일반 노코드 문헌 흐름과 연결.
- 본문 인용 예정 위치: 서론 문제 정의, 관련 연구 및 기존 서비스의 한계 절
- 검증: AIS eLibrary(aisel.aisnet.org) 공식 게재 페이지에서 저자 4인 전원, 학술지명, 권/호 확인. 쪽번호(253-273)는 VU Amsterdam 연구포털(research.vu.nl)에서 추가 확인 — **[재조사로 해결됨, 2026-08-01]**.

### [퀀트 팩터 투자 방법론] The Cross-Section of Expected Stock Returns
- 저자: Eugene F. Fama, Kenneth R. French
- 연도: 1992
- 출처: The Journal of Finance, 47(2), 427-465
- 핵심 내용: 개별 주식의 기대수익률 차이가 시장베타 하나가 아니라 기업 규모(시가총액)와 가치(장부가/시가) 등 여러 횡단면 특성(팩터)으로 설명될 수 있음을 실증적으로 보인 자산가격결정 분야의 대표적 연구.
- 본 연구와의 관련성: 본 시스템의 백테스트 엔진(`core/backtest.py`)이 여러 팩터의 횡단면 순위를 합성해 종목을 선정하는 방식이, 단일 지표가 아닌 다중 팩터로 기대수익률을 설명하려는 실증 자산가격결정 문헌의 전통과 맥을 같이한다는 방법론적 근거로 사용. 다만 본 시스템은 회귀 기반 팩터 유의성 검정을 수행하지 않고 사전에 정의된 팩터 화이트리스트를 규칙적으로 조합할 뿐이므로, 학술적 팩터 모델과 동일한 수준의 통계적 근거를 갖는다고 확대 해석하지 않는다.
- 본문 인용 예정 위치: 제안 시스템(백테스트 엔진) 절, 관련 연구 절
- 검증: Journal of Finance 서지사항(47, 427-465, 1992)을 SCIRP 참고문헌 데이터베이스, EconPapers(RePEc), Wiley Online Library 3개 독립 출처에서 일치 확인.

---

## 검증 요약 (2026-08-01 재조사 반영)

| 문헌 | 저자 확인 | 연도 확인 | 출처(권/호/쪽수) 확인 | 비고 |
|---|---|---|---|---|
| Shneiderman (2020) | O | O | 부분 확인 | 학술지 서지사항 재대조 권장 (미해결) |
| Nwokoye et al. (2025/2026) | O | 출처 간 상이 | 출처 간 상이 (early access vs 7(1) 60-69) | **부분 해결** — 최종 제출 전 IEEE Xplore 원문 재대조 필요 |
| Vilone, Sovrano, Lognoul (2024) | O | O | O | — |
| Dong et al. (2024) | O | O | O (arXiv, 학술지 미게재) | — |
| Ipeirotis & Zheng (2025) | O | O | O (arXiv) | — |
| Bailey & López de Prado (2014) | O | O | O | — |
| Grudniewicz & Ślepaczuk (2023) | O | O | **O — 해결됨** (Research in International Business and Finance, 66(C)) | 재조사 완료 |
| Binzer, Elshan, Fürstenau, Winkler (2024) | O | O | **O — 해결됨** (253-273) | 재조사 완료 |
| Fama & French (1992) — 신규 추가 | O | O | O | 3개 독립 출처로 교차 확인 |

## 다음 단계

- `citation-verification` 스킬이 이 목록을 `paper-draft-v2.md`의 본문 인용·참고문헌과 재대조했다 (`citation-check.md` 갱신 완료).
- **미해결로 남은 것**: Nwokoye et al.의 정확한 권/호/쪽수(출처 간 상이), Shneiderman의 학술지 서지사항 원문 재대조. 둘 다 존재가 확인된 실제 문헌이므로 인용 자체는 유지하되, 최종 제출 전 IEEE Xplore·IJHCI 원문에서 한 번 더 대조할 것을 권고한다.
- 팩터 투자 방법론 문헌(Fama & French, 1992)을 추가해 총 9건으로 확장했다. 2~4페이지 분량 논문의 참고문헌으로 충분한 범위다.
